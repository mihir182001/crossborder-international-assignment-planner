
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

# The maximum amount of qualifying relocation expenses that can be exempt.
RELOCATION_EXEMPTION_LIMIT = Decimal("8000.00")
CURRENCY_PRECISION = Decimal("0.01")


def calculate_assignment_benefits(
    monthly_housing_gbp,
    relocation_allowance_chf,
    moving_costs_gbp,
    temporary_housing_gbp,
    exchange_rate,
    year_number,
    temporary_housing_qualifies=True,
):
    """
    Calculate the taxable benefits and qualifying relocation
    expenses for one year of the UK assignment.
    """

    try:
        monthly_housing_gbp = Decimal(str(monthly_housing_gbp))
        relocation_allowance_chf = Decimal(str(relocation_allowance_chf))
        moving_costs_gbp = Decimal(str(moving_costs_gbp))
        temporary_housing_gbp = Decimal(str(temporary_housing_gbp))
        exchange_rate = Decimal(str(exchange_rate))

    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("All benefit amounts must be valid numbers.")

    # Check that the supplied financial amounts are valid.
    amounts = [monthly_housing_gbp, relocation_allowance_chf, moving_costs_gbp, temporary_housing_gbp, exchange_rate]

    if any(not amount.is_finite() or amount < 0 for amount in amounts):
        raise ValueError("Benefit amounts must be non-negative finite numbers.")

    if exchange_rate == 0:
        raise ValueError("Exchange rate must be greater than zero.")

    if year_number not in (1, 2):
        raise ValueError("Year number must be either 1 or 2.")

    # The employer pays the London rent directly to the landlord.
    # Actual rent is used as a provisional accommodation-benefit estimate.
    housing_benefit = monthly_housing_gbp * Decimal("12")

    # Relocation expenses and the cash allowance apply only in Year 1.
    relocation_allowance = Decimal("0.00")
    qualifying_relocation_costs = Decimal("0.00")
    non_qualifying_temporary_housing = Decimal("0.00")

    if year_number == 1:
        # Convert the cash allowance from Swiss francs into pounds.
        relocation_allowance = relocation_allowance_chf / exchange_rate

        # Actual removal costs are assumed to meet the qualifying conditions.
        qualifying_relocation_costs += moving_costs_gbp

        if temporary_housing_qualifies:
            qualifying_relocation_costs += temporary_housing_gbp
        else:
            non_qualifying_temporary_housing = temporary_housing_gbp

    # Apply the £8,000 exemption to the combined qualifying costs.
    exempt_relocation_costs = min(qualifying_relocation_costs, RELOCATION_EXEMPTION_LIMIT)

    taxable_relocation_costs = (qualifying_relocation_costs - exempt_relocation_costs) + non_qualifying_temporary_housing

    # Cash relocation allowances are treated as taxable earnings.
    taxable_cash_allowance = relocation_allowance

    # Combine the taxable accommodation and relocation amounts.
    total_taxable_benefits = (housing_benefit + taxable_cash_allowance + taxable_relocation_costs)

    return {
        "year": year_number,
        "housing_benefit_gbp": housing_benefit.quantize(
            CURRENCY_PRECISION, rounding=ROUND_HALF_UP
        ),
        "taxable_cash_allowance_gbp": taxable_cash_allowance.quantize(
            CURRENCY_PRECISION, rounding=ROUND_HALF_UP
        ),
        "qualifying_relocation_costs_gbp": qualifying_relocation_costs.quantize(
            CURRENCY_PRECISION, rounding=ROUND_HALF_UP
        ),
        "exempt_relocation_costs_gbp": exempt_relocation_costs.quantize(
            CURRENCY_PRECISION, rounding=ROUND_HALF_UP
        ),
        "taxable_relocation_costs_gbp": taxable_relocation_costs.quantize(
            CURRENCY_PRECISION, rounding=ROUND_HALF_UP
        ),
        "total_taxable_benefits_gbp": total_taxable_benefits.quantize(
            CURRENCY_PRECISION, rounding=ROUND_HALF_UP
        ),
    }
