import unittest

from fixtures import LISTING, LISTINGS_PAGE

from csfloat import Listing, ListingsPage, parse_listings_response
from csfloat.enums import ListingType, Rarity


class ListingsPayloadTestCase(unittest.TestCase):
    def test_parse_wrapped_page(self):
        listings, cursor = parse_listings_response(LISTINGS_PAGE)
        self.assertEqual(len(listings), 1)
        self.assertEqual(listings[0]["id"], LISTING["id"])
        self.assertEqual(cursor, "next-cursor")

    def test_parse_documented_array(self):
        listings, cursor = parse_listings_response([LISTING])
        self.assertEqual(len(listings), 1)
        self.assertIsNone(cursor)

    def test_listing_model_from_documented_fields(self):
        listing = Listing(data=LISTING)
        self.assertEqual(listing.listing_id, "324288155723370196")
        self.assertEqual(listing.type, ListingType.buy_now)
        self.assertEqual(listing.price, 2600.0)
        self.assertEqual(listing.state, "listed")
        self.assertEqual(listing.item.market_hash_name, "M4A4 | Poseidon (Factory New)")
        self.assertEqual(listing.item.rarity, Rarity.classified)
        self.assertEqual(listing.min_offer_price, 2210.0)
        self.assertEqual(listing.watchers, 0)

    def test_listing_model_accepts_sparse_live_reference(self):
        payload = dict(LISTING)
        payload["reference"] = {"sticker_overpay": {}}
        listing = Listing(data=payload)
        self.assertEqual(listing.reference.base_price, 0.0)
        self.assertEqual(listing.reference.predicted_price, 0.0)
        self.assertEqual(listing.reference.quantity, 0)

    def test_listings_page_exposes_cursor(self):
        page = ListingsPage(listings=[Listing(data=LISTING)], cursor="abc")
        self.assertEqual(len(page), 1)
        self.assertEqual(page.cursor, "abc")
        self.assertEqual(page.listings[0].listing_id, LISTING["id"])
