import asyncio
import unittest
import warnings
from typing import Any, Dict
from unittest.mock import patch

import csfloat
from csfloat.http import HTTPClient

SAMPLE_USER: Dict[str, Any] = {
    "avatar": "https://avatars.steamstatic.com/example.jpg",
    "flags": 0,
    "online": False,
    "stall_public": True,
    "statistics": {},
    "steam_id": "76561198000000000",
    "username": "example",
}


class FakeResponse:
    def __init__(self, payload: Any, status: int = 200) -> None:
        self.status = status
        self.reason = "OK"
        self.headers = {"content-type": "application/json"}
        self._payload = payload

    async def json(self) -> Any:
        return self._payload

    async def __aenter__(self) -> "FakeResponse":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return False


def fake_request(self, method: str, url: str, **kwargs: Any) -> FakeResponse:
    return FakeResponse(SAMPLE_USER)


def _session_of(client: csfloat.Client):
    return client.http._HTTPClient__session


class ClientSessionLifecycleTestCase(unittest.TestCase):
    def test_client_created_before_event_loop_can_request(self):
        client = csfloat.Client()
        self.assertIsNone(_session_of(client))

        async def runner():
            user = await client.get_user(76561198000000000)
            self.assertEqual(user.username, SAMPLE_USER["username"])
            session = _session_of(client)
            self.assertIsNotNone(session)
            self.assertFalse(session.closed)
            await client.close()
            self.assertIsNone(_session_of(client))
            self.assertTrue(session.closed)

        with patch("aiohttp.ClientSession.request", fake_request):
            asyncio.run(runner())

    def test_client_created_inside_async_function_can_request(self):
        async def runner():
            client = csfloat.Client()
            self.assertIsNone(_session_of(client))
            user = await client.get_user(76561198000000000)
            self.assertEqual(user.username, SAMPLE_USER["username"])
            session = _session_of(client)
            self.assertIsNotNone(session)
            self.assertFalse(session.closed)
            await client.close()
            self.assertTrue(session.closed)

        with patch("aiohttp.ClientSession.request", fake_request):
            asyncio.run(runner())

    def test_close_without_initialized_session(self):
        client = csfloat.Client()

        async def runner():
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                await client.close()
                await client.close()

            resource_warnings = [warning for warning in caught if issubclass(warning.category, ResourceWarning)]
            self.assertEqual(resource_warnings, [])
            self.assertIsNone(_session_of(client))

        asyncio.run(runner())

    def test_close_after_request_and_second_close(self):
        client = csfloat.Client()

        async def runner():
            await client.get_user(76561198000000000)
            session = _session_of(client)
            self.assertIsNotNone(session)

            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                await client.close()
                await client.close()

            resource_warnings = [warning for warning in caught if issubclass(warning.category, ResourceWarning)]
            self.assertEqual(resource_warnings, [])
            self.assertTrue(session.closed)
            self.assertIsNone(_session_of(client))

        with patch("aiohttp.ClientSession.request", fake_request):
            asyncio.run(runner())

    def test_request_after_close_recreates_session(self):
        client = csfloat.Client()

        async def runner():
            await client.get_user(76561198000000000)
            first_session = _session_of(client)
            await client.close()
            self.assertTrue(first_session.closed)

            user = await client.get_user(76561198000000000)
            second_session = _session_of(client)
            self.assertEqual(user.username, SAMPLE_USER["username"])
            self.assertIsNotNone(second_session)
            self.assertIsNot(second_session, first_session)
            self.assertFalse(second_session.closed)
            await client.close()

        with patch("aiohttp.ClientSession.request", fake_request):
            asyncio.run(runner())

    def test_open_session_is_reused(self):
        client = csfloat.Client()

        async def runner():
            await client.get_user(76561198000000000)
            first_session = _session_of(client)
            await client.get_user(76561198000000000)
            self.assertIs(_session_of(client), first_session)
            await client.close()

        with patch("aiohttp.ClientSession.request", fake_request):
            asyncio.run(runner())

    def test_start_session_reuses_open_session(self):
        http = HTTPClient()

        async def runner():
            await http.start_session()
            first_session = http._HTTPClient__session
            self.assertIsNotNone(first_session)
            await http.start_session()
            self.assertIs(http._HTTPClient__session, first_session)
            await http.close()
            self.assertTrue(first_session.closed)
            await http.close()

        asyncio.run(runner())

    def test_closed_session_is_recreated_on_start_session(self):
        http = HTTPClient()

        async def runner():
            await http.start_session()
            first_session = http._HTTPClient__session
            await first_session.close()
            self.assertTrue(first_session.closed)

            await http.start_session()
            second_session = http._HTTPClient__session
            self.assertIsNot(second_session, first_session)
            self.assertFalse(second_session.closed)
            await http.close()

        asyncio.run(runner())
