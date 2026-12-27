"""
MIT License

Copyright (c) 2023-present PaxxPatriot

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import asyncio
from typing import Any, Callable, Coroutine, Dict, List, Optional, Union

from .errors import BadRequest
from .listing import Listing, parse_listings_response


class ListingAsyncIterator:
    def __init__(
        self,
        getter: Callable[..., Coroutine[Any, Any, Any]],
        limit: Optional[int] = None,
        pagination_token: int = 0,
        cursor: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        self.limit = limit
        self.has_more = True
        self.getter = getter
        self.kwargs = dict(kwargs)
        if limit is not None and "limit" not in self.kwargs:
            self.kwargs["limit"] = limit

        self.listings: asyncio.Queue[Listing] = asyncio.Queue()
        self.pagination_token = pagination_token
        self.next_token = pagination_token + 1
        self.cursor = cursor or self.kwargs.get("cursor")
        self._use_cursor = self.cursor is not None
        self._seen_cursor_response = False

    async def __anext__(self):
        try:
            return await self.next()
        except StopAsyncIteration as e:
            raise

    def __aiter__(self):
        return self

    async def flatten(self):
        return [element async for element in self]

    async def next(self) -> Listing:
        if self.listings.empty():
            await self.fill_listings()

        try:
            return self.listings.get_nowait()
        except asyncio.QueueEmpty as e:
            raise StopAsyncIteration from e

    async def fill_listings(self):
        if not self.has_more:
            raise StopAsyncIteration

        params = dict(self.kwargs)
        if self._use_cursor:
            if self.cursor:
                params["cursor"] = self.cursor
            params.pop("page", None)
        else:
            params["page"] = self.pagination_token

        try:
            data: Union[Dict[str, Any], List[Dict[str, Any]]] = await self.getter(params=params)
            listings, cursor = parse_listings_response(data)
        except BadRequest:
            self.has_more = False
            return

        if not listings:
            self.has_more = False
            return

        for listing in reversed(listings):
            self.listings.put_nowait(Listing(data=listing))

        if cursor:
            self._use_cursor = True
            self._seen_cursor_response = True
            self.cursor = cursor
            return

        if isinstance(data, list) or self._seen_cursor_response:
            self.has_more = False
            return

        self.pagination_token = self.next_token
        self.next_token = self.pagination_token + 1
