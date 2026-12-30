"""Canadian Rent vs. Buy 20-Year Net-Worth & Opportunity-Cost Simulator."""

from .engine import (
    RentVsBuyInputs,
    RentVsBuyReport,
    YearComparison,
    ontario_toronto_ltt,
    simulate_rent_vs_buy,
)
from .lm_studio import HousingAdvisorMemo, build_housing_prompt, generate_housing_memo
from .report import render_housing_report_html

__all__ = [
    "RentVsBuyInputs",
    "YearComparison",
    "RentVsBuyReport",
    "ontario_toronto_ltt",
    "simulate_rent_vs_buy",
    "HousingAdvisorMemo",
    "build_housing_prompt",
    "generate_housing_memo",
    "render_housing_report_html",
]
