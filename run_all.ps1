# Run the whole pipeline in phase order. Usage: .\run_all.ps1
$steps = @(
 "build_dataset.py","valuation_multiples.py","deal_premium.py","target_premium.py",
 "beta_calc.py","cost_of_debt.py","final_wacc.py",
 "dcf_historicals.py","dcf_projections.py","dcf_margins.py","dcf_capex_da.py",
 "dcf_final_valuation.py","dcf_equity_value.py","hdfc_ddm.py",
 "accretion_dilution.py","post_close_tracker.py","post_close_tracker_compset.py",
 "deal_terms.py","reverse_dcf.py","actual_vs_implied.py"
)
foreach ($s in $steps) {
  Write-Host "Running $s" -ForegroundColor Cyan
  py "data_pipeline\$s"
  if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: $s" -ForegroundColor Red; break }
}
