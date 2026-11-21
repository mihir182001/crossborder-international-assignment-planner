from django.test import SimpleTestCase
from decimal import Decimal
from .swiss_tax import calculate_swiss_hypothetical_deductions
from .calculations import calculate_home_country_net_pay

class HomeCountryNetPayTests(SimpleTestCase):
    """Test the employee's net home-country pay calculation."""

    def test_home_country_net_pay(self):
        result = calculate_home_country_net_pay(
            annual_salary_chf="150000",
            annual_bonus_chf="20000",
            exchange_rate="1.10"
        )

        self.assertEqual(result["gross_employment_income_chf"], Decimal("170000"))

        self.assertEqual(result["net_pay_chf"], Decimal("127953.05"))

        self.assertEqual(result["net_pay_gbp"], Decimal("116320.95"))

class SwissTaxCalculationTests(SimpleTestCase):
    """Test the Swiss hypothetical tax calculation."""

    def test_swiss_tax_calculation(self):
        result = calculate_swiss_hypothetical_deductions("170000")

        self.assertEqual(result["employee_social_security"], Decimal("10640.20"))

        self.assertEqual(result["federal_taxable_income"], Decimal("152659.80"))

        self.assertEqual(result["zurich_taxable_income"], Decimal("151009.80"))

        self.assertEqual(result["total_swiss_income_tax"], Decimal("31406.75"))