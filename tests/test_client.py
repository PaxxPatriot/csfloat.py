import unittest
from unittest.mock import AsyncMock

from fixtures import AUTH_ME, INVENTORY_ITEM, LISTING, LISTINGS_PAGE, USER

import csfloat
from csfloat import BadArgument, Category, Listing, ListingsPage, ListingType, Rarity, SortingParameter
from csfloat.item import Item
from csfloat.user import AuthenticatedUser, User


class ClientEndpointTestCase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client = csfloat.Client()
        await self.client.http.close()

    async def asyncTearDown(self):
        await self.client.close()

    async def test_get_listings_sends_documented_parameters(self):
        self.client.http.get_all_listings = AsyncMock(return_value=LISTINGS_PAGE)

        page = await self.client.get_listings(
            cursor="abc",
            limit=10,
            sort_by=SortingParameter.lowest_price,
            category=Category.stattrak,
            def_index=7,
            min_float=0.01,
            max_float=0.07,
            rarity=Rarity.covert,
            paint_seed=661,
            paint_index=415,
            user_id="76561198084749846",
            collection="set_bravo_ii",
            min_price=100,
            max_price=5000,
            market_hash_name="AK-47 | Redline (Field-Tested)",
            type=ListingType.buy_now,
            stickers="1|0,2|1",
        )

        self.client.http.get_all_listings.assert_awaited_once_with(
            params={
                "cursor": "abc",
                "limit": 10,
                "sort_by": "lowest_price",
                "category": 2,
                "def_index": 7,
                "min_float": 0.01,
                "max_float": 0.07,
                "rarity": 6,
                "paint_seed": 661,
                "paint_index": 415,
                "user_id": "76561198084749846",
                "collection": "set_bravo_ii",
                "min_price": 100,
                "max_price": 5000,
                "market_hash_name": "AK-47 | Redline (Field-Tested)",
                "type": "buy_now",
                "stickers": "1|0,2|1",
            }
        )
        self.assertIsInstance(page, ListingsPage)
        self.assertEqual(page.cursor, "next-cursor")
        self.assertEqual(page.listings[0].listing_id, LISTING["id"])

    async def test_get_listings_accepts_documented_array_response(self):
        self.client.http.get_all_listings = AsyncMock(return_value=[LISTING])

        page = await self.client.get_listings()

        self.assertIsNone(page.cursor)
        self.assertEqual(len(page.listings), 1)

    async def test_get_listings_rejects_limit_above_documented_max(self):
        with self.assertRaises(BadArgument):
            await self.client.get_listings(limit=51)

    async def test_fetch_all_listings_follows_cursor(self):
        self.client.http.get_all_listings = AsyncMock(
            side_effect=[
                {"data": [LISTING], "cursor": "page-2"},
                {"data": [{**LISTING, "id": "2"}], "cursor": None},
            ]
        )

        listings = await (await self.client.fetch_all_listings(sort_by="most_recent")).flatten()

        self.assertEqual([listing.listing_id for listing in listings], [LISTING["id"], "2"])
        first_call = self.client.http.get_all_listings.await_args_list[0]
        second_call = self.client.http.get_all_listings.await_args_list[1]
        self.assertEqual(first_call.kwargs["params"]["sort_by"], "most_recent")
        self.assertEqual(first_call.kwargs["params"]["page"], 0)
        self.assertEqual(second_call.kwargs["params"]["cursor"], "page-2")
        self.assertNotIn("page", second_call.kwargs["params"])

    async def test_get_listing_accepts_string_id(self):
        self.client.http.get_listing = AsyncMock(return_value=LISTING)

        listing = await self.client.get_listing("324288155723370196")

        self.client.http.get_listing.assert_awaited_once_with(item_id="324288155723370196")
        self.assertIsInstance(listing, Listing)
        self.assertEqual(listing.listing_id, "324288155723370196")

    async def test_list_item_as_buy_now_uses_documented_body(self):
        self.client.http.list_item = AsyncMock(return_value=LISTING)

        listing = await self.client.list_item_as_buy_now(
            asset_id=21078095468,
            price=8900,
            max_offer_discount=1000,
            description="Just for show",
            private=True,
        )

        self.client.http.list_item.assert_awaited_once_with(
            parameters={
                "type": "buy_now",
                "asset_id": 21078095468,
                "price": 8900,
                "private": True,
                "max_offer_discount": 1000,
                "description": "Just for show",
            }
        )
        self.assertIsInstance(listing, Listing)

    async def test_list_item_as_buy_now_allows_documented_description_length(self):
        self.client.http.list_item = AsyncMock(return_value=LISTING)
        description = "x" * 180

        await self.client.list_item_as_buy_now(asset_id="1", price=100, description=description)

        self.assertEqual(self.client.http.list_item.await_args.kwargs["parameters"]["description"], description)

    async def test_list_item_as_buy_now_rejects_description_over_180(self):
        with self.assertRaises(BadArgument):
            await self.client.list_item_as_buy_now(asset_id="1", price=100, description="x" * 181)

    async def test_list_item_as_auction_uses_documented_body(self):
        self.client.http.list_item = AsyncMock(return_value={**LISTING, "type": "auction"})

        await self.client.list_item_as_auction(
            asset_id="21078095468",
            price=8900,
            duration_days=7,
            description="Korean 4x holo",
            private=True,
        )

        self.client.http.list_item.assert_awaited_once_with(
            parameters={
                "type": "auction",
                "asset_id": "21078095468",
                "reserve_price": 8900,
                "duration_days": 7,
                "private": True,
                "description": "Korean 4x holo",
            }
        )

    async def test_undocumented_user_and_stall_endpoints_still_work(self):
        self.client.http.get_user = AsyncMock(return_value=USER)
        self.client.http.get_user_stall = AsyncMock(return_value=LISTINGS_PAGE)

        user = await self.client.get_user(76561198084749846)
        stall = await self.client.get_user_stall(76561198084749846, limit=1)

        self.assertIsInstance(user, User)
        self.assertEqual(user.username, "Step7750")
        self.assertEqual(len(stall), 1)
        self.client.http.get_user_stall.assert_awaited_once_with(user_id=76561198084749846, params={"limit": 1})

    async def test_undocumented_me_inventory_and_unlist_still_work(self):
        self.client.http.me = AsyncMock(return_value=AUTH_ME)
        self.client.http.get_inventory = AsyncMock(return_value=[INVENTORY_ITEM])
        self.client.http.unlist_item = AsyncMock(return_value={"id": LISTING["id"]})

        me = await self.client.me()
        inventory = await self.client.get_inventory()
        result = await self.client.unlist_item(LISTING["id"])

        self.assertIsInstance(me, AuthenticatedUser)
        self.assertEqual(me.balance, 123.45)
        self.assertIsInstance(inventory[0], Item)
        self.assertEqual(inventory[0].asset_id, INVENTORY_ITEM["asset_id"])
        self.assertEqual(result["id"], LISTING["id"])
        self.client.http.unlist_item.assert_awaited_once_with(listing_id=LISTING["id"])
