"""
Module 1: Data Collection — Synthetic TradFi Data Generator
Generates realistic institutional portfolio data for TradFi assets.
"""
import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random
import os

fake = Faker()
random.seed(42)
np.random.seed(42)

TRADFI_ASSETS = [
    {"id": "RELIANCE", "name": "Reliance Industries Ltd", "type": "Equity", "exchange": "NSE", "sector": "Energy", "currency": "INR"},
    {"id": "TCS",       "name": "Tata Consultancy Services", "type": "Equity", "exchange": "NSE", "sector": "Technology", "currency": "INR"},
    {"id": "INFY",      "name": "Infosys Ltd",              "type": "Equity", "exchange": "NSE", "sector": "Technology", "currency": "INR"},
    {"id": "HDFC",      "name": "HDFC Bank Ltd",            "type": "Equity", "exchange": "NSE", "sector": "Finance", "currency": "INR"},
    {"id": "AAPL",      "name": "Apple Inc",                "type": "Equity", "exchange": "NYSE", "sector": "Technology", "currency": "USD"},
    {"id": "MSFT",      "name": "Microsoft Corp",           "type": "Equity", "exchange": "NYSE", "sector": "Technology", "currency": "USD"},
    {"id": "GOOGL",     "name": "Alphabet Inc",             "type": "Equity", "exchange": "NASDAQ", "sector": "Technology", "currency": "USD"},
    {"id": "GSEC2030",  "name": "Govt of India Bond 2030",  "type": "Bond",   "exchange": "BSE", "sector": "Government", "currency": "INR"},
    {"id": "USTRE2028", "name": "US Treasury 2028",         "type": "Bond",   "exchange": "OTC", "sector": "Government", "currency": "USD"},
    {"id": "SBIMF",     "name": "SBI Bluechip Fund",        "type": "MutualFund", "exchange": "BSE", "sector": "Diversified", "currency": "INR"},
    {"id": "HDFCMF",    "name": "HDFC Balanced Fund",       "type": "MutualFund", "exchange": "BSE", "sector": "Diversified", "currency": "INR"},
]

BASE_PRICES = {
    "RELIANCE": 2850.0, "TCS": 3800.0, "INFY": 1450.0, "HDFC": 1680.0,
    "AAPL": 185.0, "MSFT": 415.0, "GOOGL": 175.0,
    "GSEC2030": 98.5, "USTRE2028": 97.2,
    "SBIMF": 82.4, "HDFCMF": 65.1,
}

ACCOUNTS = [
    {"id": "ACC001", "name": "Horizon Capital Partners", "type": "Institutional", "custodian": "HDFC Custody"},
    {"id": "ACC002", "name": "Pinnacle Asset Management", "type": "Institutional", "custodian": "SBI Custody"},
    {"id": "ACC003", "name": "BlueStar Wealth Fund", "type": "HNI", "custodian": "ICICI Custody"},
]


def generate_price_history(asset_id, base_price, days=90):
    dates = [datetime.today() - timedelta(days=d) for d in range(days, -1, -1)]
    prices = [base_price]
    for _ in range(days):
        change = np.random.normal(0, 0.012)
        prices.append(max(prices[-1] * (1 + change), 1.0))
    return pd.DataFrame({"date": dates, "asset_id": asset_id, "price": prices})


def generate_positions(date=None):
    if date is None:
        date = datetime.today().strftime("%Y-%m-%d")
    rows = []
    for acc in ACCOUNTS:
        assets_subset = random.sample(TRADFI_ASSETS, k=random.randint(5, 9))
        for asset in assets_subset:
            qty = random.randint(50, 500)
            price = BASE_PRICES[asset["id"]] * (1 + np.random.normal(0, 0.01))
            rows.append({
                "report_date": date,
                "account_id": acc["id"],
                "account_name": acc["name"],
                "custodian": acc["custodian"],
                "asset_id": asset["id"],
                "asset_name": asset["name"],
                "asset_type": asset["type"],
                "exchange": asset["exchange"],
                "sector": asset["sector"],
                "currency": asset["currency"],
                "quantity": qty,
                "price": round(price, 2),
                "value": round(qty * price, 2),
                "source": "TradFi",
            })
    return pd.DataFrame(rows)


def generate_transactions(days=90):
    rows = []
    tx_id = 1000
    for day in range(days, -1, -1):
        date = (datetime.today() - timedelta(days=day)).strftime("%Y-%m-%d")
        n_tx = random.randint(2, 8)
        for _ in range(n_tx):
            acc = random.choice(ACCOUNTS)
            asset = random.choice(TRADFI_ASSETS)
            tx_type = random.choice(["BUY", "SELL", "DIVIDEND", "COUPON"])
            qty = random.randint(10, 100)
            price = BASE_PRICES[asset["id"]] * (1 + np.random.normal(0, 0.01))
            rows.append({
                "tx_id": f"TX{tx_id:05d}",
                "date": date,
                "account_id": acc["id"],
                "account_name": acc["name"],
                "asset_id": asset["id"],
                "asset_name": asset["name"],
                "asset_type": asset["type"],
                "tx_type": tx_type,
                "quantity": qty if tx_type in ["BUY", "SELL"] else 0,
                "price": round(price, 2),
                "amount": round(qty * price, 2),
                "currency": asset["currency"],
                "settlement_date": (datetime.strptime(date, "%Y-%m-%d") + timedelta(days=2)).strftime("%Y-%m-%d"),
                "source": "TradFi",
                "status": "SETTLED",
            })
            tx_id += 1
    return pd.DataFrame(rows)


def generate_all_price_history():
    dfs = []
    for asset in TRADFI_ASSETS:
        dfs.append(generate_price_history(asset["id"], BASE_PRICES[asset["id"]]))
    return pd.concat(dfs, ignore_index=True)


def save_data(output_dir="data"):
    os.makedirs(output_dir, exist_ok=True)
    positions = generate_positions()
    positions.to_csv(f"{output_dir}/tradfi_positions.csv", index=False)
    print(f"  Saved {len(positions)} TradFi positions.")

    transactions = generate_transactions()
    transactions.to_csv(f"{output_dir}/tradfi_transactions.csv", index=False)
    print(f"  Saved {len(transactions)} TradFi transactions.")

    prices = generate_all_price_history()
    prices.to_csv(f"{output_dir}/tradfi_prices.csv", index=False)
    print(f"  Saved {len(prices)} price records.")

    return positions, transactions, prices


if __name__ == "__main__":
    print("Generating TradFi synthetic data...")
    save_data()
    print("Done.")
