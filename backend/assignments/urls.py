from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("health/", views.health_check, name="health_check"),
    path("assignments/", views.assignment_list, name="assignment_list"),
    path("assignments/<int:pk>/", views.assignment_detail, name="assignment_detail"),
    path( "assignments/<int:pk>/cost-estimate/", views.assignment_cost_estimate, name="assignment-cost-estimate"),
    path("immigration/", views.immigration_information, name="immigration-information")]
