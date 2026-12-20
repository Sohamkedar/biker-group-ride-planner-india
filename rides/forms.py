from django import forms
from .models import Ride, RSVP
from groups.models import BikerGroup, GroupMembership

class RideForm(forms.ModelForm):
    start_datetime = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        help_text="When will the ride kick off?"
    )

    class Meta:
        model = Ride
        fields = ('group', 'title', 'start_location', 'end_location', 'meeting_point', 'route_description', 'start_datetime', 'max_riders', 'status')
        labels = {
            'group': 'Biker Group (Optional)',
            'title': 'Ride Title',
            'start_location': 'Start Location / City',
            'end_location': 'Destination',
            'meeting_point': 'Meeting Point & Assembly Area',
            'route_description': 'Route & Ride Details',
            'start_datetime': 'Date & Time',
            'max_riders': 'Maximum Riders Allowed (0 for unlimited)',
            'status': 'Ride Status',
        }
        help_texts = {
            'group': 'Optional: Select your biker group, or leave blank to plan a Public Ride open to all riders!',
            'title': 'e.g. Sunday Morning Breakfast Run to Lonavala',
            'start_location': 'e.g. Pune / Chandani Chowk',
            'end_location': 'e.g. Lonavala / Tiger Point',
            'meeting_point': 'Where should riders gather before the ride starts? e.g. Shell Petrol Pump, Highway Exit',
            'route_description': 'Mention planned stops, breakfast points, road quality, helmet & safety gear rules!',
            'max_riders': 'Leave as 0 if anyone can join without limit',
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['group'].required = False
        self.fields['group'].empty_label = "-- Public Ride (Open to All Riders) --"
        if user and not user.is_superuser:
            user_groups = BikerGroup.objects.filter(memberships__user=user)
            self.fields['group'].queryset = user_groups
