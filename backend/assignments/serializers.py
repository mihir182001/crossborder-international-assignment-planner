from rest_framework import serializers
from .models import Assignment

class AssignmentSerializer(serializers.ModelSerializer):
    """
    It validates the assignment details received through the API and converts them into a format that Django can store.
    """

    class Meta:
        model = Assignment
        fields ="__all__"
        read_only_fields = ("id", "created_at")  # These fields are automatically generated and should not be modified by the user


    def validate(self, data):
        """
        This function checks that the assignment dates and financial inputs are valid brfore saving the record.
        """
        start_date = data.get("start_date")
        end_date = data.get("end_date")

        # The assignment must finish after it starts
        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({"end_date": "The assignment end date must be after the start date."})

        # Ensure that financial fields are non-negative
        financial_fields = [
            "annual_salary_chf",
            "annual_bonus_chf",
            "monthly_housing_gbp",
            "relocation_allowance_chf",
            "moving_costs_gbp",
            "temporary_housing_gbp",
        
        ]
        for field in financial_fields:
            value = data.get(field)
            if value is not None and value < 0:
                raise serializers.ValidationError({field: "This field must be a non-negative number."})

        # Ensure that the exchange rate is always greater than zero
        exchange_rate = data.get("exchange_rate")
        if exchange_rate is not None and exchange_rate <= 0:
            raise serializers.ValidationError({"exchange_rate": "The exchange rate must be greater than zero."})

        return data