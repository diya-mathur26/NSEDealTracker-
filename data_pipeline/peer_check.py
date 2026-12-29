from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "cache" / "ltim_peer_check.csv"

PROMISE_BPS = 200  # margin synergy promised

# Operating (EBIT) margin, percent. Peers: FY22 full year vs Q1 FY27 quarter.
PEERS = {
    "TCS":     dict(fy22=25.3, q1fy27=24.0, src="TCS FY23 fact sheet; Q1 FY27 company results"),
    "Infosys": dict(fy22=23.0, q1fy27=21.1, src="Infosys FY23 release; Q1 FY27 company results"),
    "HCLTech":  dict(fy22=18.9, q1fy27=16.9, src="HCLTech FY22 figure still to be confirmed; Q1 FY27 results"),
}

# LTIMindtree: EBIT margin, pre-merger combined FY22 and Q2 FY27.
LTIM_FY22_EBIT = 17.8
LTIM_Q2FY27_EBIT = 15.6

rows = []
for name, p in PEERS.items():
    rows.append(dict(company=name, fy22_pct=p["fy22"], q1fy27_pct=p["q1fy27"],
                     change_bps=round((p["q1fy27"] - p["fy22"]) * 100), source=p["src"]))

ltim_bps = round((LTIM_Q2FY27_EBIT - LTIM_FY22_EBIT) * 100)
basis = "EBIT"
rows.append(dict(company="LTIMindtree", fy22_pct=LTIM_FY22_EBIT, q1fy27_pct=LTIM_Q2FY27_EBIT,
                 change_bps=ltim_bps, source="EBIT basis; latest quarter is Q2 FY27"))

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
df.assign(peer_median_bps=peer_median, ltim_relative_bps=relative, promise_bps=PROMISE_BPS,
          peer_adjusted_shortfall_bps=shortfall).to_csv(OUT, index=False)
print(f"\nSaved to {OUT}")