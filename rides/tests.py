import datetime
from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from django.urls import reverse
from groups.models import BikerGroup, GroupMembership
from rides.models import Ride, RSVP

class RidesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ridecaptain', password='password123')
        self.group = BikerGroup.objects.create(name='Pune Pistons', description='Pune club', created_by=self.user)
        GroupMembership.objects.create(group=self.group, user=self.user, role='admin')
        self.client.login(username='ridecaptain', password='password123')

    def test_ride_creation_and_rsvp(self):
        start_time = (timezone.now() + datetime.timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S')
        response = self.client.post(reverse('ride_create'), {
            'group': self.group.id,
            'title': 'Sunday Breakfast Run',
            'start_location': 'Pune',
            'end_location': 'Lonavala',
            'meeting_point': 'Baner Shell Pump',
            'route_description': 'Fun twisty ride!',
            'start_datetime': start_time,
            'max_riders': 10,
            'status': 'upcoming'
        })
        self.assertEqual(response.status_code, 302)
        ride = Ride.objects.get(title='Sunday Breakfast Run')
        self.assertEqual(ride.going_count, 1)

    def test_rsvp_api_toggle(self):
        ride = Ride.objects.create(
            group=self.group,
            title='Lonavala Ghat Run',
            created_by=self.user,
            start_location='Pune',
            end_location='Lonavala',
            meeting_point='Highway',
            route_description='Great ride',
            start_datetime=timezone.now() + datetime.timedelta(days=1),
            max_riders=5
        )

        response = self.client.post(
            reverse('rsvp_toggle', args=[ride.id]),
            data={'status': 'maybe'},
            content_type='application/json',
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['status'], 'maybe')
