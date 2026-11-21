from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, ROUND_DOWN
from .swiss_rules import calculate_swiss_social_security

# Zurich Income tax multipliers for the 2026 tax year
CANTONAL_TAX_MULTIPLIER = Decimal("0.95")
MUNCIPAL_TAX_MULTIPLIER = Decimal("1.19")

# Maximum 2026 insurance-premium deductions for a single taxpayer
FEDERAL_INSURANCE_DEDUCTION = Decimal("2700.00")
ZURICH_INSURANCE_DEDUCTION = Decimal("4350.00")

# Round the tax amounts to the nearest Swiss centime
CURRENCY_PRECISION = Decimal("0.01")

# Fedaral income tax brackets for a single taxpayer without children
FEDERAL_TAX_BRACKETS = [
    (Decimal("15200"), Decimal("0.00"), Decimal("0.0000")),
    (Decimal("33200"), Decimal("0.00"), Decimal("0.0077")),
    (Decimal("43500"), Decimal("138.60"), Decimal("0.0088")),
    (Decimal("58000"), Decimal("229.20"), Decimal("0.0264")),
    (Decimal("76200"), Decimal("612.00"), Decimal("0.0297")),
    (Decimal("82100"), Decimal("1152.50"), Decimal("0.0594")),
    (Decimal("108900"), Decimal("1502.95"), Decimal("0.0660")),
    (Decimal("141500"), Decimal("3271.75"), Decimal("0.0880")),
    (Decimal("185100"), Decimal("6140.55"), Decimal("0.1100")),
    (Decimal("793900"), Decimal("10936.55"), Decimal("0.1320")),
]

# Zurich cantonal basic income tax brackets for a single taxpayer
ZURICH_TAX_BRACKETS = [
    (Decimal("7000"), Decimal("0.00")),
    (Decimal("12000"), Decimal("0.02")),
    (Decimal("16800"), Decimal("0.03")),
    (Decimal("24800"), Decimal("0.04")),
    (Decimal("34500"), Decimal("0.05")),
    (Decimal("45700"), Decimal("0.06")),
    (Decimal("58800"), Decimal("0.07")),
    (Decimal("76400"), Decimal("0.08")),
    (Decimal("110400"), Decimal("0.09")),
    (Decimal("144100"), Decimal("0.10")),
    (Decimal("197400"), Decimal("0.11")),
    (Decimal("266700"), Decimal("0.12")),
    (None, Decimal("0.13")),
]

def calculate_progressive_tax(taxable_income, tax_brackets):
    """
    This function calculates the income tax using progressive tax brackets.
    """

    total_tax = Decimal("0.00")
    previous_limit = Decimal("0.00")

    for upper_limit, tax_rate in tax_brackets:

        if upper_limit is None:
            taxable_amount = max(taxable_income - previous_limit, Decimal("0.00"))
        else:
            taxable_amount = min( max(taxable_income - previous_limit, Decimal("0.00")), upper_limit - previous_limit)

        
        total_tax += taxable_amount * tax_rate

        if upper_limit is None or taxable_income <= upper_limit:
            break

        previous_limit = upper_limit

    return total_tax

def calculate_federal_income_tax(taxable_income):
    """
    Calculate Swiss federal income tax using the official
    2026 tariff for a single taxpayer.
    """

    try:
        taxable_income = Decimal(str(taxable_income))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Taxable income must be a valid number.")

    if not taxable_income.is_finite() or taxable_income < 0:
        raise ValueError("Taxable income must be a non-negative finite number.")

    # Federal taxable income is rounded down to the nearest CHF 100.
    taxable_income = (taxable_income / Decimal("100")).to_integral_value(rounding=ROUND_DOWN)*Decimal("100")

    # Income above CHF 793,900 is taxed at a flat 11.5%.
    if taxable_income > Decimal("793900"):
        return taxable_income * Decimal("0.1150")

    previous_limit = Decimal("0.00")

    for upper_limit, tax_at_lower_limit, tax_rate in FEDERAL_TAX_BRACKETS:

        if taxable_income <= upper_limit:
            additional_income = taxable_income - previous_limit

            return (tax_at_lower_limit + additional_income * tax_rate)

        previous_limit = upper_limit

    return Decimal("0.00")

def calculate_swiss_taxable_income(annual_employment_income):
    """
    Calculate hypothetical Swiss taxable employment income
    after employee social security, professional expenses
    and insurance-premium deductions.
    """

    try:
        annual_employment_income = Decimal(str(annual_employment_income))

    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Annual employment income must be a valid number.")

    if (not annual_employment_income.is_finite() or annual_employment_income < 0):
        raise ValueError("Annual employment income must be a non-negative number.")

    # Calculate the employee's Swiss social security contributions.
    social_security = calculate_swiss_social_security(annual_employment_income)

    total_social_security = social_security["total_contributions"]

    # Calculate net salary after employee social security deductions.
    net_salary = annual_employment_income - total_social_security

    # Apply the standard professional expense deduction.
    professional_expenses = net_salary * Decimal("0.03")

    # The standard deduction cannot be below CHF 2,000 or above CHF 4,000.
    professional_expenses = max(Decimal("2000.00"),min(professional_expenses, Decimal("4000.00")))

    # Apply the maximum eligible insurance-premium deductions.
    federal_insurance_deduction = FEDERAL_INSURANCE_DEDUCTION
    zurich_insurance_deduction = ZURICH_INSURANCE_DEDUCTION

    # Calculate taxable income separately for federal and Zurich taxes.
    federal_taxable_income = (annual_employment_income - total_social_security - professional_expenses - federal_insurance_deduction)

    zurich_taxable_income = (annual_employment_income - total_social_security - professional_expenses - zurich_insurance_deduction)

    return {
        "gross_employment_income": annual_employment_income,
        "employee_social_security": total_social_security,
        "net_salary": net_salary,
        "professional_expenses": professional_expenses,
        "federal_insurance_deduction": federal_insurance_deduction,
        "zurich_insurance_deduction": zurich_insurance_deduction,
        "federal_taxable_income": federal_taxable_income,
        "zurich_taxable_income": zurich_taxable_income,
    }


def calculate_swiss_income_tax(federal_taxable_income, zurich_taxable_income):
    """
    This calculates the Swiss federal Zurich cantonal and Zurich municipal income tax
    for a singlr taxpayer without children.
    """
    try:
        federal_taxable_income = Decimal(str(federal_taxable_income))
        zurich_taxable_income = Decimal(str(zurich_taxable_income))

    except(InvalidOperation, ValueError, TypeError):
        raise ValueError("Taxable income must be a valid number")

    if (
        not federal_taxable_income.is_finite()
        or not zurich_taxable_income.is_finite()
        or federal_taxable_income < 0
        or zurich_taxable_income < 0
    ):
        raise ValueError("Taxable income must be a non-negative number")

    # Calculate direct fedaral income tax
    federal_income_tax = calculate_federal_income_tax(federal_taxable_income)

    # Calculate the basic Zurich cantonal income tax
    basic_cantonal_tax = calculate_progressive_tax(zurich_taxable_income, ZURICH_TAX_BRACKETS)

    # Apply 2026 cantonal and municipal tax multipliers
    cantonal_income_tax = (basic_cantonal_tax*CANTONAL_TAX_MULTIPLIER)

    municipal_income_tax = (basic_cantonal_tax*MUNCIPAL_TAX_MULTIPLIER)

    # Add the three income tax components together
    total_swiss_income_tax = (
    federal_income_tax.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP)
    + cantonal_income_tax.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP)
    + municipal_income_tax.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP)
)
    return {
        "federal_taxable_income": federal_taxable_income,
        "zurich_taxable_income": zurich_taxable_income,
        "federal_income_tax": federal_income_tax.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP),
        "basic_cantonal_tax": basic_cantonal_tax.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP),
        "cantonal_income_tax": cantonal_income_tax.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP),
        "municipal_income_tax": municipal_income_tax.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP),
        "total_swiss_income_tax": total_swiss_income_tax.quantize(CURRENCY_PRECISION, rounding=ROUND_HALF_UP),
    }

def calculate_swiss_hypothetical_deductions(annual_employment_income):
    """
    Calculate the employee's Swiss hypothetical tax and
    social security deductions for the assignment.
    """

    # Calculate the employee's taxable income.
    income_result = calculate_swiss_taxable_income(annual_employment_income)

    # Calculate the federal, cantonal and municipal income taxes.
    tax_result = calculate_swiss_income_tax(income_result["federal_taxable_income"], income_result["zurich_taxable_income"])

    return {
        "gross_employment_income": income_result["gross_employment_income"],
        "employee_social_security": income_result["employee_social_security"],
        "federal_taxable_income": income_result["federal_taxable_income"],
        "zurich_taxable_income": income_result["zurich_taxable_income"],
        "federal_income_tax": tax_result["federal_income_tax"],
        "cantonal_income_tax": tax_result["cantonal_income_tax"],
        "municipal_income_tax": tax_result["municipal_income_tax"],
        "total_swiss_income_tax": tax_result["total_swiss_income_tax"],
    }