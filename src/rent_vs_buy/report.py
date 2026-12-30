"""Warm editorial HTML + inline SVG report for Canadian Rent vs. Buy Simulator."""

from __future__ import annotations

from pathlib import Path

from .engine import RentVsBuyReport


def render_housing_report_html(report: RentVsBuyReport, output_path: str | Path | None = None) -> str:
    """Render standalone warm editorial SVG net-worth curve comparing Buyer vs. Renter."""
    snaps = report.snapshots
    w, h, pad_l, pad_r, pad_t, pad_b = 760, 290, 74, 28, 24, 42
    max_y = max(max(s.buyer_net_worth, s.renter_net_worth_after_tax) for s in snaps) * 1.10
    n = max(len(snaps) - 1, 1)

    def xy(i: int, val: float) -> str:
        x = pad_l + (i / n) * (w - pad_l - pad_r)
        y = h - pad_b - (max(0.0, val) / max(max_y, 1.0)) * (h - pad_t - pad_b)
        return f"{x:.1f},{y:.1f}"

    buy_pts = " ".join(xy(i, s.buyer_net_worth) for i, s in enumerate(snaps))
    rent_pts = " ".join(xy(i, s.renter_net_worth_after_tax) for i, s in enumerate(snaps))
    rows = "\n".join(
        f"<tr><td>Year {s.year}</td><td>C${s.home_value:,.0f}</td><td>C${s.mortgage_balance:,.0f}</td>"
        f"<td>C${s.buyer_net_worth:,.0f}</td><td>C${s.renter_net_worth_after_tax:,.0f}</td>"
        f"<td style='color:{'#15803d' if s.buy_advantage >= 0 else '#b91c1c'};font-weight:600'>C${s.buy_advantage:+,.0f}</td></tr>"
        for s in snaps
    )
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Canadian Rent vs. Buy Net-Worth Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fffaf4;color:#2c1d13;margin:0;padding:32px}}
.wrap{{max-width:920px;margin:0 auto;background:#fffdf9;border:1px solid #efd8c2;border-radius:16px;padding:28px}}
h1{{margin:0 0 6px;color:#7c2d12}} .sub{{color:#6b4c3b;margin:0 0 20px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:20px}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px}}
.kpi .lbl{{font-size:12px;color:#9a3412;text-transform:uppercase}} .kpi .val{{font-size:19px;font-weight:700;margin-top:4px}}
table{{width:100%;border-collapse:collapse;font-size:13px;margin-top:18px}}
th,td{{padding:8px 10px;border-bottom:1px solid #f1dfce;text-align:right}} th:first-child,td:first-child{{text-align:left}}
th{{background:#fff4e6;color:#7c2d12}}
</style></head><body><div class="wrap">
<h1>Canadian Rent vs. Buy 20-Year Wealth Report ({report.verdict})</h1>
<p class="sub">Home C${report.inputs.home_price:,.0f} · Rent C${report.inputs.monthly_rent:,.0f}/mo · ON/Toronto LTT C${report.upfront_ltt:,.0f} · ETF {report.inputs.etf_expected_return:.1%} vs Home {report.inputs.home_appreciation:.1%}</p>
<div class="grid">
  <div class="kpi"><div class="lbl">Buyer Net Worth</div><div class="val">C${report.final_buyer_net_worth:,.0f}</div></div>
  <div class="kpi"><div class="lbl">Renter Net Worth</div><div class="val">C${report.final_renter_net_worth:,.0f}</div></div>
  <div class="kpi"><div class="lbl">Buy Advantage</div><div class="val">C${report.final_buy_advantage:+,.0f}</div></div>
  <div class="kpi"><div class="lbl">Upfront LTT</div><div class="val">C${report.upfront_ltt:,.0f}</div></div>
</div>
<svg viewBox="0 0 {w} {h}" width="100%" style="background:#fffaf2;border:1px solid #f1dfce;border-radius:12px">
  <polyline fill="none" stroke="#c2410c" stroke-width="3" points="{buy_pts}"/>
  <polyline fill="none" stroke="#15803d" stroke-width="3" stroke-dasharray="6,4" points="{rent_pts}"/>
  <text x="{pad_l+10}" y="{pad_t+14}" font-size="12" fill="#c2410c">● Buyer Liquidatable Net Worth</text>
  <text x="{pad_l+240}" y="{pad_t+14}" font-size="12" fill="#15803d">-- Renter + ETF After-Tax Net Worth</text>
</svg>
<table><thead><tr><th>Year</th><th>Home Value</th><th>Mortgage Bal</th><th>Buyer NW</th><th>Renter NW</th><th>Buy Advantage</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>
"""
    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
    return html
