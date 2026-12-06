from django.db import models

class Assignment(models.Model):
    """
    Stores the employee and financial details of an international assignment.
    """

    # Employment arrangements available for the assignment.
    EMPLOYMENT_STRUCTURE_CHOICES = [
        ("swiss_secondment", "Swiss parent remains legal employer"),
        ("uk_local_employment", "UK subsidiary becomes legal employer"),
    ]
    # Relationship between the Swiss and UK organisations
    COMPANY_RELATIONSHIP_CHOICES = [("existing_uk_subsidiary", "Existing UK subsidary within the same group"), ("new_uk_branch", "New UK branch within the same group"), ("unrelated_uk_organisation", "Unrelated UK organisation"), ("not_specified", "Not specified") ]

    
    # Employee Details
    employee_name = models.CharField(max_length=100, default="Employee")
    home_country = models.CharField(max_length=50, default="Switzerland")
    host_country = models.CharField(max_length=50, default="United Kingdom")
    home_city = models.CharField(max_length=50, default="Zurich")
    host_city = models.CharField(max_length=50, default="London")

    # Employment arrangement for the international assignment.
    employment_structure = models.CharField( max_length=30, choices=EMPLOYMENT_STRUCTURE_CHOICES, default="swiss_secondment")

    # Store the relationship between the Swiss and UK organisations
    company_relationship = models.CharField(max_length=40, choices=COMPANY_RELATIONSHIP_CHOICES, default="not_specified")

 
    # Annual compensation paid under the home country contract of employment
    annual_salary_chf = models.DecimalField(max_digits=12, decimal_places=2, default=150000)
    annual_bonus_chf = models.DecimalField(max_digits=12, decimal_places=2, default=20000)

    # Benefits and additional assignments expenses
    monthly_housing_gbp = models.DecimalField(max_digits=10, decimal_places=2, default=3000)
    relocation_allowance_chf = models.DecimalField(max_digits=10, decimal_places=2, default=5000)
    moving_costs_gbp = models.DecimalField(max_digits=10, decimal_places=2, default=6000)
    temporary_housing_gbp = models.DecimalField(max_digits=10, decimal_places=2, default=4000)

    # Exchange rate use to convert Swiss Francs (CHF) to British Pounds (GBP)
    exchange_rate = models.DecimalField(max_digits=8, decimal_places=4, default=1.10)

    # The assignment period determines which tax years and expenses apply
    start_date = models.DateField()
    end_date = models.DateField()

    # Automatically records the date and time when the assignment record is created
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee_name} - {self.home_city} to {self.host_city}"
