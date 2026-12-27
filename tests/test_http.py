import unittest
from unittest.mock import AsyncMock, patch

from csfloat.http import HTTPClient, Route


class HTTPRouteTestCase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.http = HTTPClient()
        await self.http.close()

    async def test_documented_listing_routes(self):
        with patch.object(HTTPClient, "request", new_callable=AsyncMock) as request:
            request.return_value = {"data": []}
            await self.http.get_all_listings(params={"limit": 1, "cursor": "abc"})
            route = request.await_args.args[0]
            self.assertIsInstance(route, Route)
            self.assertEqual(route.method, "GET")
            self.assertEqual(route.path, "/listings")
            self.assertEqual(request.await_args.kwargs["params"], {"limit": 1, "cursor": "abc"})

            request.return_value = {"id": "1"}
            await self.http.get_listing("324288155723370196")
            route = request.await_args.args[0]
            self.assertEqual(route.method, "GET")
            self.assertEqual(route.path, "/listings/324288155723370196")

            request.return_value = {"id": "1"}
            await self.http.list_item({"asset_id": 1, "price": 100, "type": "buy_now"})
            route = request.await_args.args[0]
            self.assertEqual(route.method, "POST")
            self.assertEqual(route.path, "/listings")
            self.assertEqual(request.await_args.kwargs["json"]["price"], 100)

    async def test_existing_undocumented_routes_are_unchanged(self):
        with patch.object(HTTPClient, "request", new_callable=AsyncMock) as request:
            request.return_value = {}
            await self.http.get_user("76561198084749846")
            self.assertEqual(request.await_args.args[0].path, "/users/76561198084749846")

            await self.http.get_user_stall("76561198084749846", params={"limit": 1})
            self.assertEqual(request.await_args.args[0].path, "/users/76561198084749846/stall")

            await self.http.me()
            self.assertEqual(request.await_args.args[0].path, "/me")

            request.return_value = []
            await self.http.get_inventory()
            self.assertEqual(request.await_args.args[0].path, "/me/inventory")

            request.return_value = {}
            await self.http.unlist_item("324288155723370196")
            route = request.await_args.args[0]
            self.assertEqual(route.method, "DELETE")
            self.assertEqual(route.path, "/listings/324288155723370196")
