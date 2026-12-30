"""CLI entrypoint for Canadian Rent vs. Buy Simulator."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import RentVsBuyInputs, simulate_rent_vs_buy
from .lm_studio import generate_housing_memo
from .report import render_housing_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rent-vs-buy", description="Canadian Rent vs. Buy Wealth Simulator.")
    parser.add_argument("--price", type=float, default=950_000.0)
    parser.add_argument("--rent", type=float, default=3_100.0)
    parser.add_argument("--horizon", type=int, default=20)
    parser.add_argument("--report", type=str, default=None)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", type=str, default="http://localhost:1234/v1")
    parser.add_argument("--model", type=str, default="local-model")
    args = parser.parse_args(argv)

    rep = simulate_rent_vs_buy(RentVsBuyInputs(home_price=args.price, monthly_rent=args.rent, horizon_years=args.horizon))
    print(
        f"Rent vs Buy ({args.horizon}Y): Verdict={rep.verdict}, Buyer=C${rep.final_buyer_net_worth:,.0f}, "
        f"Renter=C${rep.final_renter_net_worth:,.0f}, LTT=C${rep.upfront_ltt:,.0f}"
    )
    if args.lm_studio:
        memo = generate_housing_memo(rep, base_url=args.lm_studio_url, model=args.model)
        print(f"\n--- Housing Memo [{memo.source} / {memo.model}] ---\n{memo.memo_markdown}")
    if args.report:
        render_housing_report_html(rep, args.report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
