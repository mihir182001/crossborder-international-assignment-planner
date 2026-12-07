from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Assignment
from django.shortcuts import render
from .serializers import AssignmentSerializer
from .immigration import get_immigration_information
from .calculations import (calculate_annual_assignment_cost, calculate_two_year_assignment_summary)

@api_view(["GET"])
def health_check(request):
    """
    A simple health check endpoint to verify that the API is running.
    """
    return Response({"status": "ok", "message": "The API is running smoothly.", "application": "CrossBorder API"})

@api_view(["GET", "POST"])
def assignment_list(request):
    """
    This function returns all saved assignments or create a new one.
    """
    if request.method == "GET":
        assignments = Assignment.objects.all()
        serializer = AssignmentSerializer(assignments, many=True)
        return Response(serializer.data)

    # Validate the submitted details before saving an assignment
    serializer = AssignmentSerializer(data=request.data)
    if serializer.is_valid():
        assignment = serializer.save()
        return Response(AssignmentSerializer(assignment).data, status=status.HTTP_201_CREATED)

    # If the data is invalid, return the errors to the user
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["GET", "PUT", "DELETE"])
def assignment_detail(request, pk):
    """
    This function retrieves, updates, or deletes an assignment using its database ID.
    """

    # Return a 404 error if the assignment does not exist
    assignment = get_object_or_404(Assignment, pk=pk)

    if request.method == "GET":
        serializer = AssignmentSerializer(assignment)
        return Response(serializer.data)

    if request.method == "PUT":
        serializer = AssignmentSerializer(assignment, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # If the request is to delete the assignment, remove it from the database
    assignment.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
def assignment_cost_estimate(request, pk):
    """
    Calculate the employer's assignment cost for both years
    and return a combined two-year summary.
    """

    # Find the assignment using its database ID.
    assignment = get_object_or_404(Assignment, pk=pk)

    # Collect the financial details stored in the database.
    assignment_details = {
        "annual_salary_chf": assignment.annual_salary_chf,
        "annual_bonus_chf": assignment.annual_bonus_chf,
        "monthly_housing_gbp": assignment.monthly_housing_gbp,
        "relocation_allowance_chf": assignment.relocation_allowance_chf,
        "moving_costs_gbp": assignment.moving_costs_gbp,
        "temporary_housing_gbp": assignment.temporary_housing_gbp,
        "exchange_rate": assignment.exchange_rate,
    }

    # Calculate the employer's cost for the first assignment year.
    year_1_cost = calculate_annual_assignment_cost(**assignment_details, year_number=1)

    # Calculate the employer's cost for the second assignment year.
    year_2_cost = calculate_annual_assignment_cost(**assignment_details, year_number=2)

    # Combine both years into one assignment summary.
    summary = calculate_two_year_assignment_summary(year_1_cost, year_2_cost)

    return Response({
        "assignment_id": assignment.id,
        "employee_name": assignment.employee_name,
        "assignment_period": {
            "start_date": assignment.start_date,
            "end_date": assignment.end_date,
        },
        "currency": "GBP",
        "year_1": year_1_cost,
        "year_2": year_2_cost,
        "two_year_summary": summary,
        "assumptions": [
            "Swiss employer remains the legal employer.",
            "Swiss social security coverage continues subject to a valid posting certificate.",
            "Swiss employer AHV/IV/EO and unemployment insurance are included.",
            "BVG, accident insurance and family allowance contributions are excluded.",
            "UK income tax rates and thresholds are based on the 2026/2027 and 2027/2028 rules for England.",
            "Relocation exemption and accommodation benefit treatment are provisional assumptions.",
        ],
    })

@api_view(["GET"])
def immigration_information(request):
    """
    Return immigration guidance for the Swiss employee
    moving to the UK for the assignment.
    """

    # Find the assignment ID
    assignment_id = request.query_params.get("assignment_id")
    if not assignment_id:
        return Response({"error": "Missing assignment_id parameter."}, status=status.HTTP_400_BAD_REQUEST)

    # Retrieve the assignment from the database
    assignment = get_object_or_404(Assignment, pk=assignment_id)
    information = get_immigration_information(assignment)
    return Response(information)

def dashboard(request):
    """Display the CrossBorder assignment dashboard."""

    return render(request, "assignments/index.html")