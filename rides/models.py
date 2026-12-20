from django.db import models
from django.contrib.auth.models import User
from groups.models import BikerGroup

class Ride(models.Model):
    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    group = models.ForeignKey(BikerGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name='rides', help_text="Optional: Select a group if hosting for a specific club, or leave blank for a Public Ride for all riders!")
    title = models.CharField(max_length=200, help_text="e.g. Sunday Morning Breakfast Run to Lonavala")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_rides')
    start_location = models.CharField(max_length=200, help_text="e.g. Chandani Chowk, Pune")
    end_location = models.CharField(max_length=200, help_text="e.g. Tiger Point, Lonavala")
    meeting_point = models.CharField(max_length=250, help_text="Where should riders gather before the ride starts? e.g. Shell Petrol Pump, Highway Exit")
    route_description = models.TextField(help_text="Describe the route, road conditions, pitstops, and breakfast stops!")
    start_datetime = models.DateTimeField(help_text="Date & Time when the ride starts")
    max_riders = models.PositiveIntegerField(default=0, help_text="Set to 0 for unlimited riders")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['start_datetime']

    def __str__(self):
        group_name = self.group.name if self.group else "Public Ride"
        return f"{self.title} ({group_name})"

    @property
    def going_count(self):
        return self.rsvps.filter(status='going').count()

    @property
    def maybe_count(self):
        return self.rsvps.filter(status='maybe').count()

    @property
    def not_going_count(self):
        return self.rsvps.filter(status='not_going').count()

    @property
    def is_full(self):
        if self.max_riders > 0:
            return self.going_count >= self.max_riders
        return False


class RSVP(models.Model):
    STATUS_CHOICES = [
        ('going', 'Going'),
        ('maybe', 'Maybe'),
        ('not_going', 'Not Going'),
    ]

    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name='rsvps')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rsvps')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='going')
    responded_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('ride', 'user')
        ordering = ['-responded_at']

    def __str__(self):
        return f"{self.user.username} - {self.ride.title} ({self.get_status_display()})"
