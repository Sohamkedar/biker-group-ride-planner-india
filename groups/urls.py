from django.urls import path
from . import views

urlpatterns = [
    path('', views.group_list_view, name='group_list'),
    path('new/', views.group_create_view, name='group_create'),
    path('<int:group_id>/', views.group_detail_view, name='group_detail'),
    path('<int:group_id>/join-leave/', views.group_join_leave_view, name='group_join_leave'),
]
