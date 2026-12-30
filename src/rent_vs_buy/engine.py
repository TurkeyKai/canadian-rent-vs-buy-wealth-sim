"""Canadian Rent vs. Buy simulator with semi-annual mortgage compounding & ON/Toronto LTT."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RentVsBuyInputs:
    """Housing, mortgage, rent, and ETF opportunity-cost assumptions (CAD)."""

    home_price: float = 950_000.0
    down_payment_pct: float = 0.20
    mortgage_rate: float = 0.0469
    amortization_years: int = 25
    monthly_rent: float = 3_100.0
    rent_inflation: float = 0.025
    home_appreciation: float = 0.035
    property_tax_rate: float = 0.0072  # Toronto ~0.72%
    maintenance_rate: float = 0.010    # 1.0%/yr upkeep + condo/insurance
    buying_legal_closing: float = 2_500.0
    selling_realtor_pct: float = 0.05
    in_toronto: bool = True
    etf_expected_return: float = 0.068
    etf_cap_gains_tax_rate: float = 0.16  # Blended TFSA + taxable capital gains drag
    horizon_years: int = 20


@dataclass(frozen=True)
class YearComparison:
    """End-of-year liquidatable net worth for Buyer vs. Renter."""

    year: int
    home_value: float
    mortgage_balance: float
    buyer_net_worth: float
    renter_portfolio: float
    renter_net_worth_after_tax: float
    buy_advantage: float


@dataclass(frozen=True)
class RentVsBuyReport:
    """Complete Rent vs. Buy financial comparison."""

    inputs: RentVsBuyInputs
    upfront_ltt: float
    initial_cash_required: float
    monthly_mortgage_payment: float
    crossover_year_buy_wins: int | None
    final_buyer_net_worth: float
    final_renter_net_worth: float
    final_buy_advantage: float
    verdict: str
    snapshots: list[YearComparison]


def ontario_toronto_ltt(price: float, in_toronto: bool = True) -> float:
    """Compute Ontario provincial + optional City of Toronto municipal Land Transfer Tax."""
    if price <= 0:
        raise ValueError("Home price must be positive.")

    def _ltt_schedule(p: float) -> float:
        brackets = [
            (55_000.0, 0.005),
            (250_000.0, 0.010),
            (400_000.0, 0.015),
            (2_000_000.0, 0.020),
            (float("inf"), 0.025),
        ]
        tax = 0.0
        prev = 0.0
        for cap, rate in brackets:
            if p <= prev:
                break
            tax += (min(p, cap) - prev) * rate
            prev = cap
        return tax

    prov = _ltt_schedule(price)
    muni = _ltt_schedule(price) if in_toronto else 0.0
    return round(prov + muni, 2)


def _canadian_monthly_rate(nominal_rate: float) -> float:
    return (1.0 + nominal_rate / 2.0) ** (1.0 / 6.0) - 1.0


def _monthly_payment(principal: float, r_m: float, months: int) -> float:
    if r_m == 0.0:
        return principal / months
    f = (1.0 + r_m) ** months
    return principal * (r_m * f) / (f - 1.0)


def simulate_rent_vs_buy(inputs: RentVsBuyInputs) -> RentVsBuyReport:
    """Simulate month-by-month net worth of buying (PRE tax-free sale) vs. renting & investing."""
    if inputs.home_price <= 0 or inputs.monthly_rent <= 0 or inputs.horizon_years < 1:
        raise ValueError("Home price, monthly rent, and horizon must be positive.")
    if not (0.05 <= inputs.down_payment_pct <= 0.90):
        raise ValueError("Down payment percentage must be in [0.05, 0.90].")

    ltt = ontario_toronto_ltt(inputs.home_price, in_toronto=inputs.in_toronto)
    down = inputs.home_price * inputs.down_payment_pct
    upfront_cash = down + ltt + inputs.buying_legal_closing
    mortgage_bal = inputs.home_price - down

    r_m = _canadian_monthly_rate(inputs.mortgage_rate)
    pmt = _monthly_payment(mortgage_bal, r_m, inputs.amortization_years * 12)
    etf_m = (1.0 + inputs.etf_expected_return) ** (1.0 / 12.0) - 1.0
    home_m = (1.0 + inputs.home_appreciation) ** (1.0 / 12.0) - 1.0

    home_val = inputs.home_price
    rent_m = inputs.monthly_rent
    renter_port = upfront_cash
    renter_cost_basis = upfront_cash
    buyer_side_port = 0.0
    buyer_side_basis = 0.0

    snapshots: list[YearComparison] = []
    crossover: int | None = None

    for yr in range(1, inputs.horizon_years + 1):
        if yr > 1:
            rent_m *= 1.0 + inputs.rent_inflation
        for _ in range(12):
            home_val *= 1.0 + home_m
            if mortgage_bal > 1e-6:
                m_int = mortgage_bal * r_m
                m_prin = min(mortgage_bal, max(0.0, pmt - m_int))
                mortgage_bal -= m_prin
                mort_outflow = m_int + m_prin
            else:
                mort_outflow = 0.0

            owner_monthly_cost = mort_outflow + home_val * (inputs.property_tax_rate + inputs.maintenance_rate) / 12.0
            diff = owner_monthly_cost - rent_m

            renter_port *= 1.0 + etf_m
            buyer_side_port *= 1.0 + etf_m
            if diff >= 0:
                renter_port += diff
                renter_cost_basis += diff
            else:
                buyer_side_port += -diff
                buyer_side_basis += -diff

        # Liquidatable net worth at year-end (Primary Residence Exemption -> $0 cap gains tax on home)
        buyer_home_eq = home_val * (1.0 - inputs.selling_realtor_pct) - mortgage_bal
        buyer_side_tax = max(0.0, buyer_side_port - buyer_side_basis) * inputs.etf_cap_gains_tax_rate
        buyer_nw = buyer_home_eq + buyer_side_port - buyer_side_tax

        renter_tax = max(0.0, renter_port - renter_cost_basis) * inputs.etf_cap_gains_tax_rate
        renter_nw = renter_port - renter_tax
        adv = buyer_nw - renter_nw
        if crossover is None and adv > 0:
            crossover = yr

        snapshots.append(
            YearComparison(
                year=yr,
                home_value=round(home_val, 2),
                mortgage_balance=round(mortgage_bal, 2),
                buyer_net_worth=round(buyer_nw, 2),
                renter_portfolio=round(renter_port, 2),
                renter_net_worth_after_tax=round(renter_nw, 2),
                buy_advantage=round(adv, 2),
            )
        )

    last = snapshots[-1]
    verdict = "BUY_WINS" if last.buy_advantage > 10_000 else ("RENT_WINS" if last.buy_advantage < -10_000 else "NEAR_TIE")
    return RentVsBuyReport(
        inputs=inputs,
        upfront_ltt=ltt,
        initial_cash_required=round(upfront_cash, 2),
        monthly_mortgage_payment=round(pmt, 2),
        crossover_year_buy_wins=crossover,
        final_buyer_net_worth=last.buyer_net_worth,
        final_renter_net_worth=last.renter_net_worth_after_tax,
        final_buy_advantage=last.buy_advantage,
        verdict=verdict,
        snapshots=snapshots,
    )
