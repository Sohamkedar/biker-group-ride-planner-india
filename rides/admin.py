from django.contrib import admin
from .models import Ride, RSVP

class RSVPInline(admin.TabularInline):
    model = RSVP
    extra = 0

@admin.register(Ride)
class RideAdmin(admin.ModelAdmin):
    list_display = ('title', 'group', 'created_by', 'start_location', 'end_location', 'start_datetime', 'status', 'going_count')
    list_filter = ('status', 'start_datetime', 'group')
    search_fields = ('title', 'start_location', 'end_location', 'group__name', 'created_by__username')
    inlines = [RSVPInline]

@admin.register(RSVP)
class RSVPAdmin(admin.ModelAdmin):
    list_display = ('ride', 'user', 'status', 'responded_at')
    list_filter = ('status', 'responded_at')
    search_fields = ('ride__title', 'user__username')
