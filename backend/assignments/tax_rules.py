from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

# UK income tas rules for the 2026.27 tax year.
# The assigment requires these rates to be used for both years.

PERSONAL_ALLOWANCE = Decimal("12570.00")
PERSONAL_ALLOWANCE_TAPER_LIMIT = Decimal("100000.00")
BASIC_RATE_LIMIT = Decimal("37700.00")
HIGHER_RATE_LIMIT = Decimal("125140.00")
BASIC_RATE = Decimal("0.20")
HIGHER_RATE = Decimal("0.40")
ADDITIONAL_RATE = Decimal("0.45")
PENCE = Decimal("0.01")

def calculate_uk_income_tax(gross_income):
    """
    This function calculates the UK employment income tax for an individual resident in England.
    """

    try:
        gross_income = Decimal(str(gross_income))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Invalid gross income value. It must be a number.")

    if not gross_income.is_finite() or gross_income < 0:
        raise ValueError("Gross income must be a non-negative finite number.")

    # Reduce the personal allowance if the gross income exceeds the taper limit
    income_above_limit = max(gross_income - PERSONAL_ALLOWANCE_TAPER_LIMIT, Decimal("0"))
    allowance_reduction = income_above_limit / Decimal("2")
    personal_allowance = max(PERSONAL_ALLOWANCE - allowance_reduction, Decimal("0"))

    # The tax rates are applied to the income after deducting the personal allowance
    taxable_income = max(gross_income - personal_allowance, Decimal("0"))

    # Calculate the amount of income falling into each tax band
    basic_rate_income = min(taxable_income, BASIC_RATE_LIMIT)
    higher_rate_income = min(max(taxable_income - BASIC_RATE_LIMIT, Decimal("0")), HIGHER_RATE_LIMIT - BASIC_RATE_LIMIT)
    additional_rate_income = max(taxable_income - HIGHER_RATE_LIMIT, Decimal("0"))

    # Apply the relevant tax rates to each portion of the income
    basic_rate_tax = basic_rate_income * BASIC_RATE
    higher_rate_tax = higher_rate_income * HIGHER_RATE
    additional_rate_tax = additional_rate_income * ADDITIONAL_RATE

    total_tax = basic_rate_tax + higher_rate_tax + additional_rate_tax

    # Round the total tax to the nearest penny
    total_tax = total_tax.quantize(PENCE, rounding=ROUND_HALF_UP)

    return {
        "gross_income": gross_income.quantize(PENCE),
        "personal_allowance": personal_allowance.quantize(PENCE),
        "taxable_income": taxable_income.quantize(PENCE),
        "basic_rate_income": basic_rate_income.quantize(PENCE),
        "higher_rate_income": higher_rate_income.quantize(PENCE),
        "additional_rate_income": additional_rate_income.quantize(PENCE),
        "basic_rate_tax": basic_rate_tax.quantize(PENCE),
        "higher_rate_tax": higher_rate_tax.quantize(PENCE),
        "additional_rate_tax": additional_rate_tax.quantize(PENCE),
        "total_tax": total_tax,
    }



   