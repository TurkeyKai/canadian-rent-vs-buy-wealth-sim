"""Zero-dependency local LM Studio Canadian Housing & Opportunity-Cost Advisor."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .engine import RentVsBuyReport


@dataclass(frozen=True)
class HousingAdvisorMemo:
    """Structured Rent vs. Buy advisor memo from LM Studio or deterministic fallback."""

    source: str
    model: str
    memo_markdown: str


def build_housing_prompt(report: RentVsBuyReport) -> str:
    """Build a concise Canadian Rent vs. Buy analysis prompt."""
    i = report.inputs
    return (
        "You are a Canadian CFP & Real Estate Economist reviewing a Rent vs. Buy simulation.\n"
        f"Home Price: C${i.home_price:,.0f} ({i.down_payment_pct:.0%} down, Toronto LTT={'Yes' if i.in_toronto else 'No'} = C${report.upfront_ltt:,.0f})\n"
        f"Mortgage: {i.mortgage_rate:.2%} | Initial Monthly Rent: C${i.monthly_rent:,.0f} | ETF Return: {i.etf_expected_return:.1%} | Home Appreciation: {i.home_appreciation:.1%}\n"
        f"Horizon: {i.horizon_years}Y | Final Buyer Net Worth: C${report.final_buyer_net_worth:,.0f} | "
        f"Final Renter Net Worth: C${report.final_renter_net_worth:,.0f} | Buy Advantage: C${report.final_buy_advantage:+,.0f} ({report.verdict}).\n\n"
        "Give 3 concise bullets on: (1) unrecoverable cost ratio (LTT + interest + property tax vs rent), "
        "(2) opportunity cost of the down payment in Canadian ETFs, and (3) holding-period sensitivity."
    )


def _offline_memo(report: RentVsBuyReport, model: str, reason: str) -> HousingAdvisorMemo:
    i = report.inputs
    price_to_rent = i.home_price / (i.monthly_rent * 12.0)
    cross_str = f"Year {report.crossover_year_buy_wins}" if report.crossover_year_buy_wins else "never within horizon"
    md = (
        f"### Canadian Rent vs. Buy Verdict: `{report.verdict}` (Offline Fallback)\n"
        f"- **20-Year Wealth Gap**: Buying ends at **C${report.final_buyer_net_worth:,.0f}** vs. Rent-and-Invest at "
        f"**C${report.final_renter_net_worth:,.0f}** (Buy Advantage: **C${report.final_buy_advantage:+,.0f}**; crossover: **{cross_str}**).\n"
        f"- **Valuation & Friction Drag**: Price-to-annual-rent ratio is **{price_to_rent:.1f}x** with **C${report.upfront_ltt:,.0f}** "
        "in upfront Ontario/Toronto Land Transfer Tax plus 5% exit realtor friction.\n"
        "- **Rule of Thumb**: When Price-to-Rent exceeds ~22x and mortgage rates exceed ~4.5%, disciplined renters investing the monthly cash-flow savings into low-MER ETFs frequently match or outperform leveraged home equity over 10–20 years.\n"
        f"- *Note: Local LM Studio server unavailable ({reason}); deterministic Canadian housing memo used.*"
    )
    return HousingAdvisorMemo(source="offline_fallback", model=model, memo_markdown=md)


def generate_housing_memo(
    report: RentVsBuyReport,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> HousingAdvisorMemo:
    """Query local LM Studio server with graceful deterministic fallback."""
    endpoint = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.2,
        "max_tokens": 380,
        "messages": [
            {"role": "system", "content": "You are a precise Canadian personal-finance & real-estate economist."},
            {"role": "user", "content": build_housing_prompt(report)},
        ],
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer lm-studio"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        content = body["choices"][0]["message"]["content"].strip()
        if not content:
            return _offline_memo(report, model, "empty completion")
        return HousingAdvisorMemo(source="lm_studio", model=str(body.get("model") or model), memo_markdown=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError) as exc:
        return _offline_memo(report, model, str(exc))
