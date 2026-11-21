# Register the model in Django Admin
from django.contrib import admin
from .models import Assignment

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    """
    Admin interface for the Assignments model.
    """

    # Display the main assignment details in the list view
    list_display = ("employee_name", "home_country", "host_country", "employment_structure", "annual_salary_chf", "start_date", "end_date",)

    # Allow filtering by  countries and dates in the admin interface
    list_filter = ("home_country", "host_country", "start_date", "employment_structure")

    # Make the employee name and countries clickable to view details
    search_fields = ("employee_name", "home_city", "host_city")




