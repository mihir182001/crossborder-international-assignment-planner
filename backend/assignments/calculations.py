
from decimal import Decimal, InvalidOperation
from .swiss_tax import calculate_swiss_hypothetical_deductions
from .tax_rules import calculate_uk_income_tax
from .swiss_rules import calculate_swiss_employer_social_security
from .benefits import calculate_assignment_benefits


# Stop iterating once the difference between two tax estimates is less than one penny.
GROSS_UP_TOLERANCE = Decimal("0.01")

# Prevent the calculation from running indefinitely.
MAX_ITERATIONS = 1000


def calculate_tax_gross_up(taxable_assignment_income, tax_year=None):
    """
    Calculate the employer-paid UK income tax, including the
    additional tax that must be paid on the employer-paid tax.
    """

    try:
        taxable_assignment_income = Decimal(
            str(taxable_assignment_income)
        )
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(
            "Invalid taxable assignment income value. "
            "It must be a number."
        )

    if (
        not taxable_assignment_income.is_finite()
        or taxable_assignment_income < 0
    ):
        raise ValueError("Taxable assignment income must be a non-negative finite number.")

    # Start with an initial estimate of zero employer-paid tax.
    employer_paid_tax = Decimal("0.00")

    for iteration in range(1, MAX_ITERATIONS + 1):

        # Add the current tax estimate to the assignment income
        # to calculate the total grossed-up income.
        grossed_up_income = (taxable_assignment_income + employer_paid_tax)

        # Calculate the UK tax liability on the grossed-up income.
        tax_result = calculate_uk_income_tax(grossed_up_income, tax_year)

        updated_employer_paid_tax = tax_result["total_tax"]

        # Check whether the calculation has converged.
        difference = abs(updated_employer_paid_tax - employer_paid_tax)

        if difference < GROSS_UP_TOLERANCE:

            final_grossed_up_income = (
                taxable_assignment_income + updated_employer_paid_tax
            )

            final_tax_result = calculate_uk_income_tax(final_grossed_up_income, tax_year)

            return {
                "taxable_assignment_income": taxable_assignment_income,
                "employer_paid_tax": updated_employer_paid_tax,
                "grossed_up_income": final_grossed_up_income,
                "iterations": iteration,
                "tax_breakdown": final_tax_result,
            }

        # Use the latest tax estimate for the next iteration.
        employer_paid_tax = updated_employer_paid_tax

    raise ArithmeticError("The tax gross-up did not converge.")

def calculate_home_country_net_pay(annual_salary_chf, annual_bonus_chf, exchange_rate):
    """
    Calculate the employee's net home-country pay after Swiss
    hypothetical tax and employee social security deductions.
    """

    annual_salary_chf = Decimal(str(annual_salary_chf))
    annual_bonus_chf = Decimal(str(annual_bonus_chf))
    exchange_rate = Decimal(str(exchange_rate))

    # Check that the financial inputs are valid.
    if annual_salary_chf < 0 or annual_bonus_chf < 0:
        raise ValueError("Salary and bonus cannot be negative.")

    if exchange_rate <= 0:
        raise ValueError("Exchange rate must be greater than zero.")

    # Include the annual bonus in the employee's gross compensation.
    gross_employment_income = annual_salary_chf + annual_bonus_chf

    # Calculate Swiss employee social security and hypothetical income tax.
    swiss_deductions = calculate_swiss_hypothetical_deductions(gross_employment_income)

    social_security = swiss_deductions["employee_social_security"]
    hypothetical_tax = swiss_deductions["total_swiss_income_tax"]

    # Deduct both amounts from gross home-country compensation.
    net_pay_chf = (gross_employment_income - social_security - hypothetical_tax)

    # Convert the remaining net pay into British pounds.
    net_pay_gbp = net_pay_chf / exchange_rate

    return {
        "gross_employment_income_chf": gross_employment_income,
        "social_security_chf": social_security,
        "hypothetical_tax_chf": hypothetical_tax,
        "net_pay_chf": net_pay_chf.quantize(Decimal("0.01")),
        "net_pay_gbp": net_pay_gbp.quantize(Decimal("0.01")),
    }


def calculate_assignment_tax(net_home_pay_gbp, taxable_benefits_gbp, tax_year=None):
    """
    Calculate the employer-paid UK income tax on the employee's
    assignment income, including the tax-on-tax gross-up.
    """

    try:
        net_home_pay_gbp = Decimal(str(net_home_pay_gbp))
        taxable_benefits_gbp = Decimal(str(taxable_benefits_gbp))

    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Assignment income must contain valid numbers.")

    # Both components must be valid, non-negative amounts.
    if (
        not net_home_pay_gbp.is_finite()
        or not taxable_benefits_gbp.is_finite()
        or net_home_pay_gbp < 0
        or taxable_benefits_gbp < 0
    ):
        raise ValueError("Assignment income cannot be negative or non-finite.")

    # The employee's assignment income includes net home pay
    # and taxable benefits provided by the employer.
    taxable_assignment_income = (net_home_pay_gbp + taxable_benefits_gbp)

    # Calculate the UK tax that the employer must pay including the additional tax arising from the tax payment itself.
    gross_up_result = calculate_tax_gross_up(taxable_assignment_income, tax_year)

    return {
        "net_home_pay_gbp": net_home_pay_gbp,
        "taxable_benefits_gbp": taxable_benefits_gbp,
        "taxable_assignment_income_gbp": taxable_assignment_income,
        "employer_paid_uk_tax_gbp": gross_up_result["employer_paid_tax"],
        "grossed_up_income_gbp": gross_up_result["grossed_up_income"],
        "gross_up_iterations": gross_up_result["iterations"],
        "uk_tax_breakdown": gross_up_result["tax_breakdown"],
    }


def calculate_annual_assignment_cost(
    annual_salary_chf,
    annual_bonus_chf,
    monthly_housing_gbp,
    relocation_allowance_chf,
    moving_costs_gbp,
    temporary_housing_gbp,
    exchange_rate,
    year_number,
):
    """
    Calculate the employer's total cost for one year of the
    international assignment.
    """

    # Convert the financial inputs into Decimal values.
    salary_chf = Decimal(str(annual_salary_chf))
    bonus_chf = Decimal(str(annual_bonus_chf))
    exchange_rate = Decimal(str(exchange_rate))

    # Calculate total annual compensation in Swiss francs.
    gross_compensation_chf = salary_chf + bonus_chf

    # Convert the gross compensation into British pounds.
    gross_compensation_gbp = gross_compensation_chf / exchange_rate

    # Calculate the Swiss employer's social security contributions.
    swiss_employer_contributions = (calculate_swiss_employer_social_security(gross_compensation_chf))

    employer_social_security_gbp = (swiss_employer_contributions["total_contributions"] / exchange_rate)

    # Calculate the employee's net home-country pay.
    home_pay = calculate_home_country_net_pay(salary_chf, bonus_chf, exchange_rate)

    # Calculate the benefits that are taxable in the UK.
    benefits = calculate_assignment_benefits(
        monthly_housing_gbp=monthly_housing_gbp,
        relocation_allowance_chf=relocation_allowance_chf,
        moving_costs_gbp=moving_costs_gbp,
        temporary_housing_gbp=temporary_housing_gbp,
        exchange_rate=exchange_rate,
        year_number=year_number,
    )

    # Assign the correct UK tax year.
    tax_year = {1: "2026/27", 2: "2027/28"}.get(year_number)
    if tax_year is None:
        raise ValueError("Year number must be either 1 or 2.")

    # Calculate the employer-paid UK income tax on the assignment income.
    uk_tax = calculate_assignment_tax(
        net_home_pay_gbp=home_pay["net_pay_gbp"],
        taxable_benefits_gbp=benefits["total_taxable_benefits_gbp"],
        tax_year=tax_year,
    )

    
    # Calculate the actual expenses paid by the employer.
    housing_cost = Decimal(str(monthly_housing_gbp)) * Decimal("12")

    relocation_allowance = Decimal("0.00")
    moving_cost = Decimal("0.00")
    temporary_housing_cost = Decimal("0.00")

    if year_number == 1:
        relocation_allowance = (Decimal(str(relocation_allowance_chf)) / exchange_rate)
        moving_cost = Decimal(str(moving_costs_gbp))
        temporary_housing_cost = Decimal(str(temporary_housing_gbp))

    total_benefit_expenses = (housing_cost + relocation_allowance + moving_cost + temporary_housing_cost)

    # Combine salary, employer contributions, UK tax and assignment expenses.
    total_employer_cost = (gross_compensation_gbp + employer_social_security_gbp + uk_tax["employer_paid_uk_tax_gbp"] + total_benefit_expenses)

    # Compare the assignment cost with the employee's gross home pay.
    cost_multiple = total_employer_cost / gross_compensation_gbp

    return {
        "year": year_number,
        "gross_compensation_gbp": gross_compensation_gbp.quantize(Decimal("0.01")),
        "swiss_employer_social_security_gbp": employer_social_security_gbp.quantize(Decimal("0.01")),
        "employer_paid_uk_tax_gbp": uk_tax["employer_paid_uk_tax_gbp"],
        "uk_tax_breakdown": uk_tax["uk_tax_breakdown"],
        "housing_cost_gbp": housing_cost.quantize(Decimal("0.01")),
        "relocation_allowance_gbp": relocation_allowance.quantize(Decimal("0.01")),
        "moving_cost_gbp": moving_cost.quantize(Decimal("0.01")),
        "temporary_housing_cost_gbp": temporary_housing_cost.quantize(Decimal("0.01")),
        "total_benefit_expenses_gbp": total_benefit_expenses.quantize(Decimal("0.01")),
        "total_employer_cost_gbp": total_employer_cost.quantize(Decimal("0.01")),
        "cost_multiple": cost_multiple.quantize(Decimal("0.01")),
    }


def calculate_two_year_assignment_summary(year_1_cost, year_2_cost):
    """
    Combine the annual employer costs into one two-year summary.
    """

    year_1_total = year_1_cost["total_employer_cost_gbp"]
    year_2_total = year_2_cost["total_employer_cost_gbp"]

    # Add the employer's costs across both assignment years.
    total_two_year_cost = year_1_total + year_2_total

    # Calculate the employee's total gross home compensation over two years.
    total_home_compensation = (year_1_cost["gross_compensation_gbp"] + year_2_cost["gross_compensation_gbp"])

    # Compare the assignment cost with the employee's normal home pay.
    two_year_cost_multiple = ( total_two_year_cost / total_home_compensation)

    return {
        "year_1_employer_cost_gbp": year_1_total,
        "year_2_employer_cost_gbp": year_2_total,
        "two_year_employer_cost_gbp": total_two_year_cost.quantize(
            Decimal("0.01")
        ),
        "two_year_home_compensation_gbp": total_home_compensation.quantize(
            Decimal("0.01")
        ),
        "two_year_cost_multiple": two_year_cost_multiple.quantize(
            Decimal("0.01")
        ),
    }
