# Unified TradFi & DeFi Portfolio Disclosure Dashboard
### Broadridge Financial Solutions — Project Drona Capstone 2025

---

## Overview
A full-stack prototype platform that aggregates Traditional Finance (TradFi) and Decentralized Finance (DeFi) portfolio data into a unified, auditable disclosure dashboard.

## Features
| Module | Description |
|--------|-------------|
| 📊 **Overview** | KPI cards, asset allocation charts, sector treemap |
| 💼 **Holdings** | TradFi + DeFi position tables, price history charts |
| 📈 **Analytics** | Portfolio time-series, currency exposure, concentration risk |
| ⚖️ **Reconciliation** | Cross-source matching, mismatch alerts, valuation checks |
| 🔍 **Audit Trail** | Immutable event log with SHA-256 hashes, data lineage |
| 📋 **Transactions** | TradFi and DeFi transaction history with volume charts |

## Project Structure
```
tradefidashboard/
├── app.py                      # Main Streamlit dashboard
├── requirements.txt            # Python dependencies
├── modules/
│   ├── tradfi_data.py          # Synthetic TradFi data generator
│   ├── defi_data.py            # Synthetic DeFi / blockchain data
│   ├── transform.py            # Canonical Data Model (CDM) harmonization
│   ├── reconciliation.py       # Reconciliation engine + audit log
│   └── loader.py               # Data loader utility
└── data/                       # Auto-generated data files (CSV)
```

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Dashboard
```bash
streamlit run app.py
```
The dashboard opens at **http://localhost:8501**

### 3. (Optional) Pre-generate Data
```bash
python modules/tradfi_data.py
python modules/defi_data.py
```

## Technology Stack
| Component | Tool |
|-----------|------|
| Language | Python 3.10+ |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Data Processing | Pandas, NumPy |
| Data Generation | Faker |
| Blockchain Data | Simulated (Etherscan-compatible in production) |
| Streaming (prod) | Apache Kafka |
| Orchestration (prod) | Apache Airflow |
| Transformation (prod) | dbt |

## Data Sources
- **TradFi**: Synthetic positions, transactions, and EOD prices for NSE/BSE/NYSE equities, bonds, and mutual funds
- **DeFi**: Synthetic Ethereum wallet holdings, token balances (ETH, BTC, USDC, USDT, WBTC, UNI, AAVE, etc.)
- **Prices**: Simulated historical price series based on realistic volatility parameters

## Capstone Modules Delivered
1. ✅ Data Collection Module (tradfi_data.py, defi_data.py)
2. ✅ Data Transformation Module (transform.py)
3. ✅ Unified Portfolio Engine (loader.py + CDM)
4. ✅ Reconciliation Engine (reconciliation.py)
5. ✅ Audit & Compliance Module (audit trail in reconciliation.py)
6. ✅ Visualization Dashboard (app.py — 6 pages)
7. ✅ Reporting Module (summary stats, export-ready DataFrames)

## Authors
Project Drona Faculty Group — Broadridge Capstone 2025
