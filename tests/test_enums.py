import unittest

from csfloat import Category, ListingType, Rarity, SortingParameter


class EnumCoverageTestCase(unittest.TestCase):
    def test_documented_sort_values(self):
        self.assertEqual(
            {member.value for member in SortingParameter},
            {
                "lowest_price",
                "highest_price",
                "most_recent",
                "expires_soon",
                "lowest_float",
                "highest_float",
                "best_deal",
                "highest_discount",
                "float_rank",
                "num_bids",
            },
        )

    def test_documented_category_values(self):
        self.assertEqual(Category.any, 0)
        self.assertEqual(Category.normal, 1)
        self.assertEqual(Category.stattrak, 2)
        self.assertEqual(Category.souvenir, 3)

    def test_documented_listing_types(self):
        self.assertEqual(ListingType.buy_now.value, "buy_now")
        self.assertEqual(ListingType.auction.value, "auction")

    def test_documented_rarity_values(self):
        self.assertEqual(Rarity.any, 0)
        self.assertEqual(Rarity.consumer, 1)
        self.assertEqual(Rarity.industrial, 2)
        self.assertEqual(Rarity.mil_spec, 3)
        self.assertEqual(Rarity.restricted, 4)
        self.assertEqual(Rarity.classified, 5)
        self.assertEqual(Rarity.covert, 6)
        self.assertEqual(Rarity.contraband, 7)
