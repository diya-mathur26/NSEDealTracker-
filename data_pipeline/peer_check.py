from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "cache" / "ltim_peer_check.csv"

PROMISE_BPS = 200  # margin synergy promised

# Operating (EBIT) margin, percent. Peers: FY23 full year vs Q1 FY27 quarter.
PEERS = {
    "TCS":     dict(fy23=24.1, q1fy27=24.0, src="TCS FY23 release; Q1 FY27 company results"),
    "Infosys": dict(fy23=21.0, q1fy27=21.1, src="Infosys FY23 release; Q1 FY27 company results"),
    "HCLTech":  dict(fy23=18.2, q1fy27=16.9, src="Q4 FY23 sector dashboard (EBIT/revenue); Q1 FY27 results"),
}

# LTIMindtree: your own earlier EBITDA check from synergy_realization.py.
# If you can get FY23 EBIT margin, put it here and use the EBIT line instead (cleaner comparison).
LTIM_CHANGE_BPS = -104          # EBITDA margin, FY23 baseline to Q1 FY27
LTIM_FY23_EBIT = None           # FILL if available; Q1 FY27 EBIT margin is 15.5%
LTIM_Q1FY27_EBIT = 15.5

rows = []
for name, p in PEERS.items():
    rows.append(dict(company=name, fy23_pct=p["fy23"], q1fy27_pct=p["q1fy27"],
                     change_bps=round((p["q1fy27"] - p["fy23"]) * 100), source=p["src"]))

ltim_bps = LTIM_CHANGE_BPS
basis = "EBITDA (your earlier check)"
if LTIM_FY23_EBIT is not None:
    ltim_bps = round((LTIM_Q1FY27_EBIT - LTIM_FY23_EBIT) * 100)
    basis = "EBIT"
rows.append(dict(company="LTIMindtree", fy23_pct=LTIM_FY23_EBIT, q1fy27_pct=LTIM_Q1FY27_EBIT,
                 change_bps=ltim_bps, source=f"{basis} basis"))

df = pd.DataFrame(rows)
peer_change = df[df.company != "LTIMindtree"]["change_bps"]
peer_median = float(peer_change.median())
peer_mean = float(peer_change.mean())

relative = ltim_bps - peer_median
shortfall = PROMISE_BPS - relative

print(df.to_string(index=False))
print(f"\nPeer median change: {peer_median:+.0f} bps | peer mean: {peer_mean:+.0f} bps")
print(f"LTIMindtree change: {ltim_bps:+d} bps ({basis})")
print(f"LTIM relative to peer median: {relative:+.0f} bps")
print(f"Promised {PROMISE_BPS} bps of extra margin -> peer-adjusted shortfall about {shortfall:.0f} bps")
if LTIM_FY23_EBIT is None:
    print("\nNOTE: LTIM figure is EBITDA while peers are EBIT. Fill LTIM_FY23_EBIT for a like-for-like check.")

df.assign(peer_median_bps=peer_median, ltim_relative_bps=relative, promise_bps=PROMISE_BPS,
          peer_adjusted_shortfall_bps=shortfall).to_csv(OUT, index=False)
print(f"\nSaved to {OUT}")