from django.urls import path
from . import views

urlpatterns = [
    path('', views.ride_list_view, name='ride_list'),
    path('new/', views.ride_create_view, name='ride_create'),
    path('<int:ride_id>/', views.ride_detail_view, name='ride_detail'),
    path('<int:ride_id>/edit/', views.ride_edit_view, name='ride_edit'),
    path('<int:ride_id>/cancel/', views.ride_cancel_view, name='ride_cancel'),
    path('<int:ride_id>/rsvp/', views.rsvp_toggle_view, name='rsvp_toggle'),
]
