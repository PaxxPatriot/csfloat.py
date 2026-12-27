import json
import logging
import unittest
from typing import Any, Dict, List, Optional
from unittest.mock import patch

from multidict import CIMultiDict

import csfloat
from csfloat import HTTPException, RateLimited
from csfloat.http import HTTPClient, Route

RATE_LIMIT_BODY = {"message": "You are being rate limited."}
NOW = 1_700_000_000


class FakeResponse:
    def __init__(
        self,
        status: int,
        *,
        headers: Optional[Dict[str, str]] = None,
        body: Any = None,
        reason: str = "OK",
    ) -> None:
        self.status = status
        self.reason = reason
        self.headers = CIMultiDict(headers or {})
        if body is None:
            self._body = None
        else:
            self._body = body
            self.headers.setdefault("content-type", "application/json")

    async def json(self) -> Any:
        if isinstance(self._body, str):
            return json.loads(self._body)
        return self._body

    async def __aenter__(self) -> "FakeResponse":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return False


class FakeSession:
    def __init__(self, responses: List[FakeResponse]) -> None:
        self.responses = list(responses)
        self.calls: List[Dict[str, Any]] = []
        self.closed = False

    def request(self, method: str, url: str, **kwargs: Any) -> FakeResponse:
        self.calls.append({"method": method, "url": url, **kwargs})
        if not self.responses:
            raise AssertionError("No fake responses remaining")
        return self.responses.pop(0)

    async def close(self) -> None:
        self.closed = True


class RateLimitHandlingTestCase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.http = HTTPClient()
        await self.http.close()
        self.sleeps: List[float] = []

        async def fake_sleep(seconds: float) -> None:
            self.sleeps.append(seconds)

        self.sleep_patcher = patch("csfloat.http.asyncio.sleep", fake_sleep)
        self.sleep_patcher.start()
        self.time_patcher = patch("csfloat.http.time.time", return_value=NOW)
        self.time_patcher.start()

    async def asyncTearDown(self):
        self.time_patcher.stop()
        self.sleep_patcher.stop()
        await self.http.close()

    def _install_session(self, responses: List[FakeResponse]) -> FakeSession:
        session = FakeSession(responses)
        self.http._HTTPClient__session = session
        return session

    def _rate_limited_response(self, retry_after: Optional[int] = 1) -> FakeResponse:
        headers = {"content-type": "application/json"}
        if retry_after is not None:
            headers["X-Ratelimit-Reset"] = str(NOW + retry_after)
        return FakeResponse(
            429,
            headers=headers,
            body=RATE_LIMIT_BODY,
            reason="Too Many Requests",
        )

    async def test_ratelimit_reset_header_is_honored_and_request_succeeds(self):
        session = self._install_session(
            [
                self._rate_limited_response(1),
                FakeResponse(
                    200,
                    headers={"content-type": "application/json"},
                    body={"data": [{"id": "1"}]},
                ),
            ]
        )

        data = await self.http.request(Route("GET", "/listings"))

        self.assertEqual(data, {"data": [{"id": "1"}]})
        self.assertEqual(self.sleeps, [1])
        self.assertEqual(len(session.calls), 2)

    async def test_missing_reset_header_uses_default_delay(self):
        self._install_session(
            [
                self._rate_limited_response(None),
                FakeResponse(200, headers={"content-type": "application/json"}, body={"data": []}),
            ]
        )

        data = await self.http.request(Route("GET", "/listings"))

        self.assertEqual(data, {"data": []})
        self.assertEqual(self.sleeps, [600])

    async def test_past_reset_header_does_not_wait_negative_seconds(self):
        self._install_session(
            [
                FakeResponse(
                    429,
                    headers={"content-type": "application/json", "X-Ratelimit-Reset": str(NOW - 30)},
                    body=RATE_LIMIT_BODY,
                    reason="Too Many Requests",
                ),
                FakeResponse(200, headers={"content-type": "application/json"}, body={"data": []}),
            ]
        )

        data = await self.http.request(Route("GET", "/listings"))

        self.assertEqual(data, {"data": []})
        self.assertEqual(self.sleeps, [0])

    async def test_exhausted_retries_raise_rate_limited(self):
        session = self._install_session(
            [
                self._rate_limited_response(1),
                self._rate_limited_response(1),
                self._rate_limited_response(1),
                self._rate_limited_response(1),
                self._rate_limited_response(8),
            ]
        )

        with self.assertRaises(RateLimited) as ctx:
            await self.http.request(Route("GET", "/listings"))

        error = ctx.exception
        self.assertIsInstance(error, HTTPException)
        self.assertEqual(error.status, 429)
        self.assertEqual(error.retry_after, 8)
        self.assertEqual(str(error), "Too many requests. Retry in 8.00 seconds.")
        self.assertEqual(self.sleeps, [1, 1, 1, 1])
        self.assertEqual(len(session.calls), 5)

    async def test_get_all_listings_raises_rate_limited_instead_of_returning_none(self):
        self._install_session([self._rate_limited_response(1) for _ in range(5)])

        with self.assertRaises(RateLimited):
            await self.http.get_all_listings()

    async def test_client_get_user_raises_rate_limited(self):
        client = csfloat.Client()
        await client.http.close()
        client.http._HTTPClient__session = FakeSession([self._rate_limited_response(2) for _ in range(5)])

        try:
            with self.assertRaises(RateLimited) as ctx:
                await client.get_user(1)
            self.assertEqual(ctx.exception.retry_after, 2)
        finally:
            await client.close()

    async def test_rate_limited_is_exported(self):
        self.assertIs(csfloat.RateLimited, RateLimited)
        self.assertTrue(issubclass(RateLimited, HTTPException))

    async def test_request_log_does_not_include_api_key(self):
        self.http.set_api_key("SECRET_API_KEY")
        self._install_session([FakeResponse(200, headers={"content-type": "application/json"}, body={"ok": True})])

        with self.assertLogs("csfloat.http", level="INFO") as captured:
            await self.http.request(Route("GET", "/me"))

        joined = "\n".join(captured.output)
        self.assertNotIn("SECRET_API_KEY", joined)
        self.assertIn("[redacted]", joined)
