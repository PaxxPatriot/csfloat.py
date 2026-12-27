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

import logging
from typing import Any, Dict, List, Optional, Union

from .enums import Category, ListingType, Rarity, SortingParameter
from .errors import BadArgument
from .http import HTTPClient
from .item import Item
from .iterators import ListingAsyncIterator
from .listing import Listing, ListingsPage, parse_listings_response
from .user import AuthenticatedUser, User

__all__ = ("Client",)


_log = logging.getLogger(__name__)

_MAX_DESCRIPTION_LENGTH = 180


def _enum_value(value: Any) -> Any:
    return value.value if hasattr(value, "value") else value


def _listing_query_params(
    *,
    cursor: Optional[str] = None,
    limit: Optional[int] = None,
    sort_by: Optional[Union[SortingParameter, str]] = None,
    category: Optional[Union[Category, int]] = None,
    def_index: Optional[Union[int, str]] = None,
    min_float: Optional[float] = None,
    max_float: Optional[float] = None,
    rarity: Optional[Union[Rarity, int]] = None,
    paint_seed: Optional[int] = None,
    paint_index: Optional[int] = None,
    user_id: Optional[Union[int, str]] = None,
    collection: Optional[str] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None,
    market_hash_name: Optional[str] = None,
    type: Optional[Union[ListingType, str]] = None,
    stickers: Optional[str] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    params: Dict[str, Any] = {}
    values = {
        "cursor": cursor,
        "limit": limit,
        "sort_by": _enum_value(sort_by) if sort_by is not None else None,
        "category": _enum_value(category) if category is not None else None,
        "def_index": def_index,
        "min_float": min_float,
        "max_float": max_float,
        "rarity": _enum_value(rarity) if rarity is not None else None,
        "paint_seed": paint_seed,
        "paint_index": paint_index,
        "user_id": user_id,
        "collection": collection,
        "min_price": min_price,
        "max_price": max_price,
        "market_hash_name": market_hash_name,
        "type": _enum_value(type) if type is not None else None,
        "stickers": stickers,
    }
    for key, value in values.items():
        if value is not None:
            params[key] = value
    if extra:
        params.update(extra)
    return params


class Client:
    def __init__(self, debug: bool = False):
        self.http: HTTPClient = HTTPClient()

    def set_api_key(self, *, api_key: str):
        self.http.set_api_key(api_key)

    async def close(self) -> None:
        """*coroutine*
        Closes the `aiohttp.ClientSession`.
        """
        await self.http.close()

    async def get_listings(
        self,
        *,
        cursor: Optional[str] = None,
        limit: int = 50,
        sort_by: Optional[Union[SortingParameter, str]] = None,
        category: Optional[Union[Category, int]] = None,
        def_index: Optional[Union[int, str]] = None,
        min_float: Optional[float] = None,
        max_float: Optional[float] = None,
        rarity: Optional[Union[Rarity, int]] = None,
        paint_seed: Optional[int] = None,
        paint_index: Optional[int] = None,
        user_id: Optional[Union[int, str]] = None,
        collection: Optional[str] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        market_hash_name: Optional[str] = None,
        type: Optional[Union[ListingType, str]] = None,
        stickers: Optional[str] = None,
        **kwargs: Any,
    ) -> ListingsPage:
        """*coroutine*
        Return one page of active listings.

        Parameters match the `CSFloat documentation <https://docs.csfloat.com/#get-all-listings>`_.
        ``limit`` defaults to 50 and cannot exceed 50. Pass ``cursor`` from a previous
        :class:`ListingsPage` to fetch the next results.

        Returns
        -------
        :class:`ListingsPage`
        """
        if limit > 50:
            raise BadArgument("limit can't be greater than 50")

        params = _listing_query_params(
            cursor=cursor,
            limit=limit,
            sort_by=sort_by,
            category=category,
            def_index=def_index,
            min_float=min_float,
            max_float=max_float,
            rarity=rarity,
            paint_seed=paint_seed,
            paint_index=paint_index,
            user_id=user_id,
            collection=collection,
            min_price=min_price,
            max_price=max_price,
            market_hash_name=market_hash_name,
            type=type,
            stickers=stickers,
            extra=kwargs,
        )
        data = await self.http.get_all_listings(params=params)
        listings, next_cursor = parse_listings_response(data)
        return ListingsPage(listings=[Listing(data=listing_data) for listing_data in listings], cursor=next_cursor)

    async def fetch_all_listings(self, **kwargs) -> ListingAsyncIterator:
        """*coroutine*
        Returns an AsyncIterator that iterates over **all** listings of csfloat. The result can be filtered by passing parameters as `kwargs` to the method.
        A list of accepted parameters can be found at the `CSFloat documentation <https://docs.csfloat.com/#get-all-listings>`_.


        Returns
        -------
        :class:`ListingAsyncIterator` of :class:`Listing`
        """

        return ListingAsyncIterator(self.http.get_all_listings, **kwargs)

    async def get_listing(self, id: int | str) -> Listing:
        """*coroutine*
        Return a specific listing.

        Returns
        -------
        :class:`Listing`
        """
        data = await self.http.get_listing(item_id=id)
        return Listing(data=data)

    async def get_user(self, id: int | str) -> User:
        """*coroutine*
        Return a specific user.

        Returns
        -------
        :class:`User`
        """
        data = await self.http.get_user(user_id=id)
        return User(data=data)

    async def get_user_stall(self, id: int | str, *, limit: int = 40, **kwargs) -> List[Listing]:
        """*coroutine*
        Return the listings in a stall of a specific user.

        The parameters are the same as for getting global listings.
        Find a list of accepted parameters at the `CSFloat documentation <https://docs.csfloat.com/#get-all-listings>`_.

        Returns
        -------
        List[:class:`Listing`]
        """

        params = {
            "limit": limit,
        }
        params = params | kwargs
        data = await self.http.get_user_stall(user_id=id, params=params)
        listings, _ = parse_listings_response(data)
        return [Listing(data=listing_data) for listing_data in listings]

    async def me(self) -> AuthenticatedUser:
        """*coroutine*
        Returns the authenticated user.

        Returns
        -------
        :class:`AuthenticatedUser`
        """
        data = await self.http.me()
        return AuthenticatedUser(data=data["user"])

    async def get_inventory(self) -> List[Item]:
        """*coroutine*
        Return a list of the items in the user's inventory.

        Returns
        -------
        :class:`List` of :class:`Item`
        """
        data = await self.http.get_inventory()
        return [Item(data=item_data) for item_data in data]

    async def list_item_as_buy_now(
        self,
        asset_id: str | int,
        price: int,
        *,
        max_offer_discount: Optional[int] = None,
        description: Optional[str] = "",
        private: bool = False,
    ) -> Listing:
        if isinstance(description, str) and len(description) > _MAX_DESCRIPTION_LENGTH:
            raise BadArgument("description can't be longer than 180 characters")

        params = {
            "type": "buy_now",
            "asset_id": asset_id,
            "price": price,
            "private": private,
        }

        if max_offer_discount is not None:
            params["max_offer_discount"] = max_offer_discount

        if description != "":
            params["description"] = description

        data = await self.http.list_item(parameters=params)
        return Listing(data=data)

    async def list_item_as_auction(
        self, asset_id: str | int, price: int, duration_days: int, *, description: Optional[str] = "", private: bool = False
    ) -> Listing:
        if duration_days not in [1, 3, 5, 7, 14]:
            raise BadArgument("duration_days has to be a value of 1, 3, 5, 7 or 14")

        if isinstance(description, str) and len(description) > _MAX_DESCRIPTION_LENGTH:
            raise BadArgument("description can't be longer than 180 characters")

        params = {
            "type": "auction",
            "asset_id": asset_id,
            "reserve_price": price,
            "duration_days": duration_days,
            "private": private,
        }

        if description != "":
            params["description"] = description

        data = await self.http.list_item(parameters=params)
        return Listing(data=data)

    async def unlist_item(self, listing_id: int | str):
        data = await self.http.unlist_item(listing_id=listing_id)
        return data
