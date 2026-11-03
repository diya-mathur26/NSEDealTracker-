# Runs the pipeline in phase order. Usage:
#   .\run_all.ps1               full run: re-downloads live yfinance data (slow) and refreshes the supporting DCF numbers
#   .\run_all.ps1 -Phase7Only   only the steps the verdicts depend on (fast)
# Left out on purpose: rag_pipeline.py and claim_extraction.py (slow, need an OpenRouter key),
# verify_inputs.py (network check), and the Streamlit page. Run those by hand.
param([switch]$Phase7Only)

$early = @(
  "build_dataset.py","valuation_multiples.py","deal_premium.py","target_premium.py",
  "beta_calc.py","cost_of_debt.py","final_wacc.py",
  "dcf_historicals.py","dcf_projections.py","dcf_margins.py","dcf_capex_da.py",
  "dcf_final_valuation.py","dcf_equity_value.py","hdfc_ddm.py",
  "post_close_tracker.py","post_close_tracker_compset.py",
  "promoter_overlay.py","synergy_realization.py","synergy_manual_rows.py"
)
$phase7 = @(
  "accretion_dilution.py",
  "deal_terms.py","fill_deal.py","deal_terms.py",
  "reverse_dcf.py","price_test.py","actual_vs_implied.py","pvr_inox_check.py","adani_ev.py",
  "promise_table.py","peer_check.py","count_trailing.py"
)
if ($Phase7Only) { $steps = $phase7 } else { $steps = $early + $phase7 }

Push-Location data_pipeline    # the scripts were written to run from inside this folder
try {
  foreach ($s in $steps) {
    Write-Host "Running $s" -ForegroundColor Cyan
    py $s
    if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: $s" -ForegroundColor Red; exit 1 }
  }
} finally { Pop-Location }

Write-Host "Running tests" -ForegroundColor Cyan
py tests\test_pipeline_outputs.py
if ($LASTEXITCODE -ne 0) { Write-Host "TESTS FAILED" -ForegroundColor Red; exit 1 }
Write-Host "Pipeline finished" -ForegroundColor Green