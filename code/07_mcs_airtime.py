"""MCS sensitivity and PHY-rate constants used in Table 3.

802.11ax 20 MHz minimum input sensitivity (Rohde & Schwarz 802.11be technology
introduction, 2022, Table 6-4) and the associated PHY rates. The exact K_eq
exchange table is produced from data/processed/keq_tail.json (see scripts/mcs_airtime.py
and scripts/aris_verify/run_audit.py); this script intentionally writes only
the MCS operating-point constants so no grid-truncated K_eq table can reappear.
"""
import json
from pathlib import Path

ROOT = Path.cwd()
RATES = {"MCS0": 8.6, "MCS1": 17.2, "MCS2": 25.8, "MCS3": 34.4,
         "MCS4": 51.6, "MCS5": 68.8, "MCS6": 77.4, "MCS7": 86.0}
SENS = {"MCS0": -82, "MCS1": -79, "MCS2": -77, "MCS3": -74,
        "MCS4": -70, "MCS5": -66, "MCS6": -65, "MCS7": -64}

if __name__ == "__main__":
    res = {"sensitivity": SENS, "rates": RATES}
    out = ROOT / "data" / "processed" / "mcs_airtime.json"
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("wrote", out)
