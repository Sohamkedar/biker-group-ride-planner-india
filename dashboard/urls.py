from django.urls import path
from . import views

urlpatterns = [
    path('', views.rider_panel_overview, name='overview'),
    path('admin-panel/', views.staff_dashboard_overview, name='staff_dashboard'),
    path('chart-data/', views.dashboard_chart_data, name='dashboard_chart_data'),
]
