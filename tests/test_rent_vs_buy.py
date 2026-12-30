"""Unit tests for Canadian Rent vs. Buy Simulator."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from rent_vs_buy import (
    RentVsBuyInputs,
    generate_housing_memo,
    ontario_toronto_ltt,
    render_housing_report_html,
    simulate_rent_vs_buy,
)
from rent_vs_buy.cli import main as cli_main


class TestRentVsBuy(unittest.TestCase):
    def test_toronto_ltt_is_double_ontario_provincial_ltt(self) -> None:
        prov = ontario_toronto_ltt(1_000_000.0, in_toronto=False)
        both = ontario_toronto_ltt(1_000_000.0, in_toronto=True)
        self.assertAlmostEqual(both, 2.0 * prov, places=2)
        self.assertAlmostEqual(prov, 16_475.0, places=2)

    def test_high_home_appreciation_favors_buying(self) -> None:
        rep = simulate_rent_vs_buy(RentVsBuyInputs(home_appreciation=0.06, etf_expected_return=0.05, horizon_years=20))
        self.assertEqual(rep.verdict, "BUY_WINS")
        self.assertGreater(rep.final_buy_advantage, 0.0)

    def test_high_etf_return_and_low_rent_favors_renting(self) -> None:
        rep = simulate_rent_vs_buy(
            RentVsBuyInputs(home_price=1_100_000.0, monthly_rent=2_600.0, home_appreciation=0.02, etf_expected_return=0.085)
        )
        self.assertEqual(rep.verdict, "RENT_WINS")
        self.assertLess(rep.final_buy_advantage, 0.0)

    def test_snapshots_length_matches_horizon(self) -> None:
        rep = simulate_rent_vs_buy(RentVsBuyInputs(horizon_years=12))
        self.assertEqual(len(rep.snapshots), 12)
        self.assertLess(rep.snapshots[-1].mortgage_balance, rep.snapshots[0].mortgage_balance)

    def test_invalid_down_payment_raises_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_rent_vs_buy(RentVsBuyInputs(down_payment_pct=0.01))

    def test_warm_svg_report_renders(self) -> None:
        rep = simulate_rent_vs_buy(RentVsBuyInputs(horizon_years=10))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "housing.html"
            html = render_housing_report_html(rep, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", html)

    def test_lm_studio_live_mock_and_offline_fallback(self) -> None:
        rep = simulate_rent_vs_buy(RentVsBuyInputs(horizon_years=10))
        fake_resp = MagicMock()
        fake_resp.read.return_value = json.dumps(
            {"model": "qwen2.5-7b", "choices": [{"message": {"content": "- Toronto double LTT raises breakeven horizon."}}]}
        ).encode("utf-8")
        fake_resp.__enter__.return_value = fake_resp
        with patch("urllib.request.urlopen", return_value=fake_resp):
            live = generate_housing_memo(rep, model="qwen2.5-7b")
        self.assertEqual(live.source, "lm_studio")
        self.assertIn("LTT", live.memo_markdown)

        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            fb = generate_housing_memo(rep)
        self.assertEqual(fb.source, "offline_fallback")
        self.assertIn("Price-to-annual-rent", fb.memo_markdown)

    def test_cli_with_lm_studio_flag(self) -> None:
        buf = io.StringIO()
        with patch("urllib.request.urlopen", side_effect=OSError("offline")), patch("sys.stdout", buf):
            rc = cli_main(["--horizon", "10", "--lm-studio"])
        self.assertEqual(rc, 0)
        self.assertIn("Housing Memo [offline_fallback", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
