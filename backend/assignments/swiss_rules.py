
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

AHV_IV_EO_RATE = Decimal("0.053")
UNEMPLOYMENT_INSURANCE_RATE = Decimal("0.011")

# Annual income ceiling for unemployment insurance contributions
UNEMPLOYMENT_INSURANCE_LIMIT = Decimal("148200.00")

# Round monetary contributions to the nearest centime
CURRENCY_PRECISION = Decimal("0.01")


def calculate_swiss_social_security(annual_employment_income):
    """
    This function calculates the Swiss social security contributions
    (AHV/IV/EO and unemployment insurance) based on annual employment income.
    """

    try:
        annual_employment_income = Decimal(str(annual_employment_income))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Annual employment income must be a valid number.")

    if (not annual_employment_income.is_finite() or annual_employment_income < 0):
        raise ValueError("Annual employment income must be a non-negative finite number.")

    # AHV, IV and EO are calculated together at the employee rate.
    ahv_iv_eo = (annual_employment_income * AHV_IV_EO_RATE)

    # Unemployment insurance contributions are subject to an annual income ceiling.
    insured_unemployment_income = min(annual_employment_income, UNEMPLOYMENT_INSURANCE_LIMIT)
    unemployment_insurance = (insured_unemployment_income * UNEMPLOYMENT_INSURANCE_RATE)

    # Calculate the employee's total social security contributions.
    total_contributions = (ahv_iv_eo + unemployment_insurance)

    return {
        "annual_employment_income": annual_employment_income,
        "ahv_iv_eo": ahv_iv_eo.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP),
        "unemployment_insurance": unemployment_insurance.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP),
        "total_contributions": total_contributions.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP),
    }


def calculate_swiss_employer_social_security(annual_employment_income):
    """
    Calculate the Swiss employer's share of AHV/IV/EO
    and unemployment insurance contributions.
    """

    try:
        annual_employment_income = Decimal(str(annual_employment_income))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Annual employment income must be a valid number.")

    if ( not annual_employment_income.is_finite() or annual_employment_income < 0):
        raise ValueError("Annual employment income must be a non-negative finite number.")

    # The employer pays the same 5.3% AHV/IV/EO rate as the employee.
    ahv_iv_eo = annual_employment_income * AHV_IV_EO_RATE

    # Employer unemployment insurance is capped at CHF 148,200.
    insured_unemployment_income = min(annual_employment_income,UNEMPLOYMENT_INSURANCE_LIMIT)

    unemployment_insurance = (insured_unemployment_income * UNEMPLOYMENT_INSURANCE_RATE)

    total_contributions = ahv_iv_eo + unemployment_insurance

    return {
        "annual_employment_income": annual_employment_income,
        "ahv_iv_eo": ahv_iv_eo.quantize(
            CURRENCY_PRECISION, rounding=ROUND_HALF_UP
        ),
        "unemployment_insurance": unemployment_insurance.quantize(
            CURRENCY_PRECISION, rounding=ROUND_HALF_UP
        ),
        "total_contributions": total_contributions.quantize(
            CURRENCY_PRECISION, rounding=ROUND_HALF_UP
        ),
    }
