from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
t = pd.read_csv(HERE / "deal_terms.csv").set_index("deal")
r = t.loc["Adani-Ambuja/ACC"]

AMBUJA_EQUITY = float(r["calc_equity_cr"])   # Rs 385 x shares, 100% basis
REV = float(r["target_revenue_cr"])          # CY2021 consolidated net sales
EBITDA = float(r["target_ebitda_cr"])        # CY2021 consolidated EBITDA (includes 100% of ACC)
PAT = float(r["target_pat_cr"])              # attributable to Ambuja holders

ACC_SHARES_CR = 18.83        # approximate, check ACC's annual report
ACC_OFFER = 2300.0          # Adani's offer price per ACC share
ACC_MINORITY = 0.4995       # share of ACC not owned by Ambuja
NET_DEBT = None             # FILL: Ambuja consolidated 31 Dec 2021 borrowings minus cash, bank balances and liquid
                            # investments, in Rs cr (negative means net cash)

acc_minority_value = ACC_SHARES_CR * ACC_OFFER * ACC_MINORITY
ev_ex_debt = AMBUJA_EQUITY + acc_minority_value

print(f"Ambuja equity at the offer price (100%): Rs {AMBUJA_EQUITY:,.0f} cr")
print(f"ACC minority at Rs {ACC_OFFER:,.0f} per share: Rs {acc_minority_value:,.0f} cr")
print(f"EV before net debt: Rs {ev_ex_debt:,.0f} cr\n")

print("Multiples against CY2021 (EV before net debt is an upper bound):")
print(f"   EV/EBITDA {ev_ex_debt / EBITDA:.1f}x | EV/Revenue {ev_ex_debt / REV:.2f}x | P/E on equity {AMBUJA_EQUITY / PAT:.1f}x\n")

print("Sensitivity to net cash (Rs cr -> EV/EBITDA):")
for cash in (0, 3000, 6000, 9000):
    print(f"   net cash {cash:>5,}: EV Rs {ev_ex_debt - cash:,.0f} cr -> {(ev_ex_debt - cash) / EBITDA:.1f}x")

if NET_DEBT is not None:
    ev = ev_ex_debt + NET_DEBT
    print(f"\nWith net debt of Rs {NET_DEBT:,.0f} cr: EV Rs {ev:,.0f} cr | EV/EBITDA {ev / EBITDA:.1f}x | EV/Revenue {ev / REV:.2f}x")

    HOLCIM_EV_CR = 88140.0     # Holcim's EV for Ambuja + ACC at 100% (CHF 11.3 bn at 78), net of Dec 2021 net cash
HOLCIM_LTM_MULT = 14.5     # Holcim's EV/EBITDA, last twelve months to Q1 2022
print("\nCross-check against Holcim's transaction factsheet (15 May 2022):")
print(f"   Holcim EV Rs {HOLCIM_EV_CR:,.0f} cr, {HOLCIM_LTM_MULT}x LTM EBITDA")
print(f"   Implied net cash: Rs {ev_ex_debt - HOLCIM_EV_CR:,.0f} cr (derived, not a balance-sheet figure)")
print(f"   Holcim EV / CY2021 EBITDA: {HOLCIM_EV_CR / EBITDA:.1f}x")