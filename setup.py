"""
Setup script — generates all synthetic data files before running the dashboard.
Run this once: python setup.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

print("=" * 55)
print("  Unified TradFi & DeFi Dashboard — Setup")
print("=" * 55)

print("\n[1/2] Generating TradFi synthetic data...")
from modules.tradfi_data import save_data as tf_save
tf_save("data")

print("\n[2/2] Generating DeFi synthetic data...")
from modules.defi_data import save_data as df_save
df_save("data")

print("\n✅ All data generated in ./data/")
print("\nRun the dashboard with:")
print("  streamlit run app.py\n")
