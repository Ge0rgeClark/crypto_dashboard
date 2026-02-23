"""
Populate the database with fake crypto data.
Run once:  python seed_data.py
"""

import random
from datetime import datetime, timedelta, timezone
from app import app
from models import db, CryptoAsset, PriceHistory

COINS = [
    ("WarpCoin",    "WARP",  4_521.30,  85_000_000_000,  2.4,  "🚀"),
    ("MoonDoge",    "MDOGE", 0.073,     12_500_000_000, -1.8,  "🐕"),
    ("SolariX",     "SLX",   187.42,    42_000_000_000,  5.1,  "☀️"),
    ("NebulaNet",   "NEBU",  34.19,     8_300_000_000,  -0.6,  "🌌"),
    ("QuantumBit",  "QBIT",  1_205.00,  61_000_000_000,  3.3,  "⚛️"),
    ("ByteForge",   "BFRG",  0.52,      1_200_000_000,  -4.2,  "🔨"),
    ("AetherFlow",  "AETH",  89.10,     19_500_000_000,  1.0,  "💨"),
    ("CryptoNova",  "CNOVA", 12.75,     3_800_000_000,   7.8,  "🌟"),
    ("TitanChain",  "TITAN", 560.00,    28_000_000_000, -2.1,  "⛓️"),
    ("PixelVault",  "PXVT",  2.34,      780_000_000,     0.3,  "🎮"),
]

DAYS = 30


def generate_price_history(base_price: float, volatility: float = 0.04) -> list[float]:
    """Return a list of 30 daily prices via a random walk."""
    random.seed(hash(base_price))  # reproducible per coin
    prices = []
    price = base_price * random.uniform(0.7, 1.0)  # start lower than current
    for _ in range(DAYS):
        change = random.gauss(0, volatility)
        price *= 1 + change
        price = max(price, 0.001)
        prices.append(round(price, 6))
    return prices


def seed():
    with app.app_context():
        db.create_all()

        # Skip if data already exists
        if CryptoAsset.query.first():
            print("Database already seeded. Skipping.")
            return

        now = datetime.now(timezone.utc)

        for name, symbol, price, mcap, change, emoji in COINS:
            asset = CryptoAsset(
                name=name,
                symbol=symbol,
                current_price=price,
                market_cap=mcap,
                change_24h=change,
                logo_emoji=emoji,
            )
            db.session.add(asset)
            db.session.flush()  # get asset.id

            history_prices = generate_price_history(price)
            for i, hp in enumerate(history_prices):
                ts = now - timedelta(days=DAYS - i)
                ph = PriceHistory(asset_id=asset.id, price=hp, timestamp=ts)
                db.session.add(ph)

        db.session.commit()
        print(f"Seeded {len(COINS)} coins with {DAYS}-day price history each.")


if __name__ == "__main__":
    seed()
