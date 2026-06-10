"""
Module 2: Data Transformation — Canonical Data Model (CDM) Harmonization
Transforms TradFi and DeFi raw records into a unified schema.
"""
import pandas as pd
import numpy as np
import hashlib
import json
from datetime import datetime

USD_TO_INR = 83.5  # Fixed rate for prototype; use live FX in production


def hash_record(record: dict) -> str:
    """Generate SHA-256 fingerprint for a data record."""
    record_str = json.dumps(record, sort_keys=True, default=str)
    return hashlib.sha256(record_str.encode()).hexdigest()[:16]


def normalize_tradfi(df: pd.DataFrame) -> pd.DataFrame:
    """Transform TradFi positions into CDM format."""
    cdm_rows = []
    for _, row in df.iterrows():
        value_usd = row["value"] / USD_TO_INR if row["currency"] == "INR" else row["value"]
        record = {
            "cdm_id": f"CDM-TF-{row['asset_id']}-{row['account_id']}",
            "report_date": str(row.get("report_date", datetime.today().strftime("%Y-%m-%d"))),
            "account_id": row["account_id"],
            "account_name": row.get("account_name", ""),
            "asset_id": row["asset_id"],
            "asset_name": row["asset_name"],
            "asset_type": row["asset_type"],
            "asset_class": "Traditional",
            "exchange_chain": row.get("exchange", ""),
            "sector": row.get("sector", ""),
            "currency_native": row["currency"],
            "quantity": float(row["quantity"]),
            "price_native": float(row["price"]),
            "value_native": float(row["value"]),
            "value_usd": round(value_usd, 2),
            "value_inr": round(value_usd * USD_TO_INR, 2),
            "source_system": "TradFi",
            "ingestion_ts": datetime.utcnow().isoformat(),
            "reconciled": False,
            "reconcile_status": "PENDING",
        }
        record["data_hash"] = hash_record(record)
        cdm_rows.append(record)
    return pd.DataFrame(cdm_rows)


def normalize_defi(df: pd.DataFrame) -> pd.DataFrame:
    """Transform DeFi positions into CDM format."""
    cdm_rows = []
    for _, row in df.iterrows():
        value_usd = float(row.get("value_usd", row.get("value", 0)))
        record = {
            "cdm_id": f"CDM-DF-{row['asset_id']}-{row['account_id']}",
            "report_date": str(row.get("report_date", datetime.today().strftime("%Y-%m-%d"))),
            "account_id": row["account_id"],
            "account_name": row.get("wallet_label", ""),
            "asset_id": row["asset_id"],
            "asset_name": row["asset_name"],
            "asset_type": row["asset_type"],
            "asset_class": "Digital",
            "exchange_chain": row.get("chain", ""),
            "sector": row.get("protocol", "DeFi"),
            "currency_native": "USD",
            "quantity": float(row["quantity"]),
            "price_native": float(row.get("price_usd", 0)),
            "value_native": value_usd,
            "value_usd": round(value_usd, 2),
            "value_inr": round(value_usd * USD_TO_INR, 2),
            "source_system": "DeFi",
            "ingestion_ts": datetime.utcnow().isoformat(),
            "reconciled": False,
            "reconcile_status": "PENDING",
        }
        record["data_hash"] = hash_record(record)
        cdm_rows.append(record)
    return pd.DataFrame(cdm_rows)


def build_unified_portfolio(tradfi_df: pd.DataFrame, defi_df: pd.DataFrame) -> pd.DataFrame:
    """Combine normalized TradFi and DeFi into a single unified portfolio."""
    tf_cdm = normalize_tradfi(tradfi_df)
    df_cdm = normalize_defi(defi_df)
    unified = pd.concat([tf_cdm, df_cdm], ignore_index=True)
    unified["value_usd"] = pd.to_numeric(unified["value_usd"], errors="coerce").fillna(0)
    unified["value_inr"] = pd.to_numeric(unified["value_inr"], errors="coerce").fillna(0)
    return unified


def get_portfolio_summary(unified_df: pd.DataFrame) -> dict:
    """Compute high-level portfolio summary statistics."""
    total_usd = unified_df["value_usd"].sum()
    tradfi_usd = unified_df[unified_df["source_system"] == "TradFi"]["value_usd"].sum()
    defi_usd = unified_df[unified_df["source_system"] == "DeFi"]["value_usd"].sum()
    return {
        "total_value_usd": round(total_usd, 2),
        "total_value_inr": round(total_usd * USD_TO_INR, 2),
        "tradfi_value_usd": round(tradfi_usd, 2),
        "defi_value_usd": round(defi_usd, 2),
        "tradfi_pct": round(tradfi_usd / total_usd * 100, 1) if total_usd else 0,
        "defi_pct": round(defi_usd / total_usd * 100, 1) if total_usd else 0,
        "num_positions": len(unified_df),
        "num_accounts": unified_df["account_id"].nunique(),
        "num_assets": unified_df["asset_id"].nunique(),
        "as_of": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    }
