"""
Module 1b: Data Collection — Synthetic DeFi / Blockchain Data Generator
Simulates Ethereum/crypto wallet holdings, token balances, and on-chain transactions.
In production this would call Etherscan API / Alchemy / The Graph.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

random.seed(99)
np.random.seed(99)

DEFI_ASSETS = [
    {"id": "ETH",   "name": "Ethereum",          "type": "Crypto",    "chain": "Ethereum",  "protocol": "Native"},
    {"id": "BTC",   "name": "Bitcoin",            "type": "Crypto",    "chain": "Bitcoin",   "protocol": "Native"},
    {"id": "USDC",  "name": "USD Coin",           "type": "Stablecoin","chain": "Ethereum",  "protocol": "Circle"},
    {"id": "USDT",  "name": "Tether USD",         "type": "Stablecoin","chain": "Ethereum",  "protocol": "Tether"},
    {"id": "WBTC",  "name": "Wrapped Bitcoin",    "type": "DeFi Token","chain": "Ethereum",  "protocol": "BitGo"},
    {"id": "UNI",   "name": "Uniswap",            "type": "DeFi Token","chain": "Ethereum",  "protocol": "Uniswap"},
    {"id": "AAVE",  "name": "Aave Token",         "type": "DeFi Token","chain": "Ethereum",  "protocol": "Aave"},
    {"id": "MATIC", "name": "Polygon",            "type": "Crypto",    "chain": "Polygon",   "protocol": "Native"},
    {"id": "SOL",   "name": "Solana",             "type": "Crypto",    "chain": "Solana",    "protocol": "Native"},
    {"id": "LINK",  "name": "Chainlink",          "type": "DeFi Token","chain": "Ethereum",  "protocol": "Chainlink"},
]

BASE_PRICES_USD = {
    "ETH": 3400.0, "BTC": 67000.0, "USDC": 1.0, "USDT": 1.0,
    "WBTC": 66800.0, "UNI": 8.5, "AAVE": 95.0, "MATIC": 0.72,
    "SOL": 155.0, "LINK": 14.2,
}

WALLETS = [
    {"id": "0xA1b2...F3c4", "label": "Horizon Capital ETH Wallet", "account_id": "ACC001", "chain": "Ethereum"},
    {"id": "0xD5e6...G7h8", "label": "Pinnacle DeFi Wallet",       "account_id": "ACC002", "chain": "Ethereum"},
    {"id": "0xJ9k0...L1m2", "label": "BlueStar Crypto Fund",       "account_id": "ACC003", "chain": "Polygon"},
]

DEFI_PROTOCOLS = [
    {"name": "Uniswap V3",  "type": "DEX",     "wallet_id": "0xA1b2...F3c4", "asset": "ETH",  "amount": 3.5,  "value_usd": 11900},
    {"name": "Aave V3",     "type": "Lending",  "wallet_id": "0xA1b2...F3c4", "asset": "USDC", "amount": 25000,"value_usd": 25000},
    {"name": "Uniswap V3",  "type": "DEX",     "wallet_id": "0xD5e6...G7h8", "asset": "WBTC", "amount": 0.5,  "value_usd": 33400},
    {"name": "Aave V3",     "type": "Lending",  "wallet_id": "0xJ9k0...L1m2", "asset": "MATIC","amount": 50000,"value_usd": 36000},
]


def generate_defi_positions(date=None):
    if date is None:
        date = datetime.today().strftime("%Y-%m-%d")
    rows = []
    for wallet in WALLETS:
        assets_subset = random.sample(DEFI_ASSETS, k=random.randint(3, 6))
        for asset in assets_subset:
            if asset["type"] == "Stablecoin":
                qty = round(random.uniform(5000, 50000), 2)
            elif asset["id"] in ["BTC", "WBTC"]:
                qty = round(random.uniform(0.1, 2.0), 6)
            elif asset["id"] == "ETH":
                qty = round(random.uniform(1, 20), 4)
            else:
                qty = round(random.uniform(50, 2000), 2)

            price = BASE_PRICES_USD[asset["id"]] * (1 + np.random.normal(0, 0.015))
            value_usd = qty * price
            rows.append({
                "report_date": date,
                "wallet_id": wallet["id"],
                "wallet_label": wallet["label"],
                "account_id": wallet["account_id"],
                "asset_id": asset["id"],
                "asset_name": asset["name"],
                "asset_type": asset["type"],
                "chain": asset["chain"],
                "protocol": asset["protocol"],
                "currency": "USD",
                "quantity": qty,
                "price_usd": round(price, 4),
                "value_usd": round(value_usd, 2),
                "value": round(value_usd, 2),
                "source": "DeFi",
                "block_timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                "tx_hash": f"0x{random.randint(10**60, 10**63):064x}"[:66],
            })
    return pd.DataFrame(rows)


def generate_defi_transactions(days=90):
    rows = []
    tx_id = 5000
    for day in range(days, -1, -1):
        date = datetime.today() - timedelta(days=day)
        n_tx = random.randint(1, 5)
        for _ in range(n_tx):
            wallet = random.choice(WALLETS)
            asset = random.choice(DEFI_ASSETS)
            tx_type = random.choice(["TRANSFER_IN", "TRANSFER_OUT", "SWAP", "STAKE", "UNSTAKE"])
            if asset["type"] == "Stablecoin":
                qty = round(random.uniform(500, 10000), 2)
            else:
                qty = round(random.uniform(0.01, 5.0), 6)
            price = BASE_PRICES_USD[asset["id"]]
            block_num = 19000000 + random.randint(0, 500000)
            rows.append({
                "tx_id": f"DEFTX{tx_id:05d}",
                "date": date.strftime("%Y-%m-%d"),
                "block_number": block_num,
                "block_timestamp": date.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "wallet_id": wallet["id"],
                "account_id": wallet["account_id"],
                "asset_id": asset["id"],
                "asset_name": asset["name"],
                "asset_type": asset["type"],
                "chain": asset["chain"],
                "tx_type": tx_type,
                "quantity": qty,
                "price_usd": round(price, 4),
                "amount_usd": round(qty * price, 2),
                "gas_fee_usd": round(random.uniform(1, 25), 2),
                "tx_hash": f"0x{random.randint(10**60, 10**63):064x}"[:66],
                "source": "DeFi",
                "status": "CONFIRMED",
            })
            tx_id += 1
    return pd.DataFrame(rows)


def generate_defi_price_history(days=90):
    rows = []
    for asset in DEFI_ASSETS:
        base = BASE_PRICES_USD[asset["id"]]
        prices = [base]
        for _ in range(days):
            change = np.random.normal(0, 0.025)
            prices.append(max(prices[-1] * (1 + change), 0.0001))
        for i, d in enumerate(range(days, -1, -1)):
            date = datetime.today() - timedelta(days=d)
            rows.append({"date": date.strftime("%Y-%m-%d"), "asset_id": asset["id"], "price_usd": round(prices[i], 4)})
    return pd.DataFrame(rows)


def generate_protocol_positions():
    return pd.DataFrame(DEFI_PROTOCOLS)


def save_data(output_dir="data"):
    os.makedirs(output_dir, exist_ok=True)
    positions = generate_defi_positions()
    positions.to_csv(f"{output_dir}/defi_positions.csv", index=False)
    print(f"  Saved {len(positions)} DeFi positions.")

    transactions = generate_defi_transactions()
    transactions.to_csv(f"{output_dir}/defi_transactions.csv", index=False)
    print(f"  Saved {len(transactions)} DeFi transactions.")

    prices = generate_defi_price_history()
    prices.to_csv(f"{output_dir}/defi_prices.csv", index=False)
    print(f"  Saved {len(prices)} DeFi price records.")

    protocols = generate_protocol_positions()
    protocols.to_csv(f"{output_dir}/defi_protocols.csv", index=False)
    print(f"  Saved {len(protocols)} DeFi protocol positions.")

    return positions, transactions, prices, protocols


if __name__ == "__main__":
    print("Generating DeFi synthetic data...")
    save_data()
    print("Done.")
