"""
Utility: Load or generate all project data.
Called by the Streamlit app at startup.
"""
import os
import pandas as pd
from modules.tradfi_data import generate_positions as tf_positions, generate_transactions as tf_tx, generate_all_price_history as tf_prices
from modules.defi_data import generate_defi_positions as df_positions, generate_defi_transactions as df_tx, generate_defi_price_history as df_prices, generate_protocol_positions as df_protocols
from modules.transform import build_unified_portfolio, get_portfolio_summary
from modules.reconciliation import run_position_reconciliation, run_valuation_reconciliation, generate_audit_log

DATA_DIR = "data"

def load_all():
    os.makedirs(DATA_DIR, exist_ok=True)

    # TradFi
    tf_path = f"{DATA_DIR}/tradfi_positions.csv"
    if os.path.exists(tf_path):
        tradfi_pos = pd.read_csv(tf_path)
    else:
        tradfi_pos = tf_positions()
        tradfi_pos.to_csv(tf_path, index=False)

    tf_tx_path = f"{DATA_DIR}/tradfi_transactions.csv"
    if os.path.exists(tf_tx_path):
        tradfi_transactions = pd.read_csv(tf_tx_path)
    else:
        tradfi_transactions = tf_tx()
        tradfi_transactions.to_csv(tf_tx_path, index=False)

    tf_px_path = f"{DATA_DIR}/tradfi_prices.csv"
    if os.path.exists(tf_px_path):
        tradfi_prices = pd.read_csv(tf_px_path)
    else:
        tradfi_prices = tf_prices()
        tradfi_prices.to_csv(tf_px_path, index=False)

    # DeFi
    df_path = f"{DATA_DIR}/defi_positions.csv"
    if os.path.exists(df_path):
        defi_pos = pd.read_csv(df_path)
    else:
        defi_pos = df_positions()
        defi_pos.to_csv(df_path, index=False)

    df_tx_path = f"{DATA_DIR}/defi_transactions.csv"
    if os.path.exists(df_tx_path):
        defi_transactions = pd.read_csv(df_tx_path)
    else:
        defi_transactions = df_tx()
        defi_transactions.to_csv(df_tx_path, index=False)

    df_px_path = f"{DATA_DIR}/defi_prices.csv"
    if os.path.exists(df_px_path):
        defi_prices = pd.read_csv(df_px_path)
    else:
        defi_prices = df_prices()
        defi_prices.to_csv(df_px_path, index=False)

    df_proto_path = f"{DATA_DIR}/defi_protocols.csv"
    if os.path.exists(df_proto_path):
        defi_protocols = pd.read_csv(df_proto_path)
    else:
        defi_protocols = df_protocols()
        defi_protocols.to_csv(df_proto_path, index=False)

    # Build unified portfolio
    unified = build_unified_portfolio(tradfi_pos, defi_pos)
    summary = get_portfolio_summary(unified)

    # Reconciliation
    position_recon = run_position_reconciliation(tradfi_pos, defi_pos)
    valuation_recon = run_valuation_reconciliation(tradfi_prices, defi_prices)
    audit_log = generate_audit_log()

    return {
        "tradfi_positions": tradfi_pos,
        "tradfi_transactions": tradfi_transactions,
        "tradfi_prices": tradfi_prices,
        "defi_positions": defi_pos,
        "defi_transactions": defi_transactions,
        "defi_prices": defi_prices,
        "defi_protocols": defi_protocols,
        "unified": unified,
        "summary": summary,
        "position_recon": position_recon,
        "valuation_recon": valuation_recon,
        "audit_log": audit_log,
    }
