LISTING = {
    "id": "324288155723370196",
    "created_at": "2021-06-13T20:45:21.311794Z",
    "type": "buy_now",
    "price": 260000,
    "state": "listed",
    "seller": {
        "avatar": "https://example.com/avatar.jpg",
        "flags": 435,
        "online": True,
        "stall_public": True,
        "statistics": {
            "median_trade_time": 236,
            "total_failed_trades": 0,
            "total_trades": 24,
            "total_verified_trades": 24,
        },
        "steam_id": "76561198084749846",
        "username": "Step7750",
    },
    "reference": {
        "base_price": 250000,
        "float_factor": 1.0,
        "predicted_price": 255000,
        "quantity": 12,
        "last_updated": "2021-06-13T20:45:21.311794Z",
    },
    "item": {
        "asset_id": "22547095285",
        "def_index": 16,
        "paint_index": 449,
        "paint_seed": 700,
        "float_value": 0.02796577662229538,
        "icon_url": "icon",
        "d_param": "17054198177995786400",
        "is_stattrak": False,
        "is_souvenir": False,
        "rarity": 5,
        "quality": 4,
        "market_hash_name": "M4A4 | Poseidon (Factory New)",
        "tradable": 0,
        "inspect_link": "steam://inspect",
        "has_screenshot": True,
        "item_name": "M4A4 | Poseidon",
        "wear_name": "Factory New",
    },
    "is_seller": False,
    "min_offer_price": 221000,
    "max_offer_discount": 1500,
    "is_watchlisted": False,
    "watchers": 0,
}

LISTINGS_PAGE = {
    "data": [LISTING],
    "cursor": "next-cursor",
}

USER = {
    "avatar": "https://example.com/avatar.jpg",
    "away": False,
    "flags": 48,
    "obfuscated_id": "9169061817522033479",
    "has_valid_steam_api_key": True,
    "online": False,
    "stall_public": True,
    "statistics": {
        "median_trade_time": 305,
        "total_failed_trades": 0,
        "total_trades": 13,
        "total_verified_trades": 13,
    },
    "steam_id": "76561198084749846",
    "username": "Step7750",
}

AUTH_ME = {
    "user": {
        **USER,
        "email": "user@example.com",
        "balance": 12345,
        "pending_balance": 100,
        "statistics": {
            "median_trade_time": 305,
            "total_failed_trades": 0,
            "total_trades": 13,
            "total_verified_trades": 13,
            "total_sales": 5000,
            "total_purchases": 2500,
        },
        "preferences": {"offers_enabled": True, "max_offer_discount": 1500},
        "payment_accounts": {"stripe_connect": "acct_1", "stripe_customer": "cus_1"},
    }
}

INVENTORY_ITEM = {
    "asset_id": "21078095468",
    "def_index": 60,
    "paint_index": 77,
    "paint_seed": 346,
    "float_value": 0.26,
    "icon_url": "icon",
    "market_hash_name": "M4A1-S | Boreal Forest (Field-Tested)",
    "rarity": 2,
    "is_stattrak": False,
    "is_souvenir": False,
}
