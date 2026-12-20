from django.contrib import admin
from .models import RiderProfile

@admin.register(RiderProfile)
class RiderProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'bike_model', 'city', 'phone_number', 'date_joined_platform')
    list_filter = ('city', 'date_joined_platform')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'user__email', 'bike_model', 'city')
