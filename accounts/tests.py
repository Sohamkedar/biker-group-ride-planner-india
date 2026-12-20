from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from accounts.models import RiderProfile

class AccountsTests(TestCase):
    def test_rider_profile_auto_created(self):
        user = User.objects.create_user(username='testrider', password='password123')
        self.assertTrue(hasattr(user, 'profile'))
        self.assertIsInstance(user.profile, RiderProfile)

    def test_signup_view(self):
        response = self.client.post(reverse('signup'), {
            'username': 'newrider',
            'first_name': 'New',
            'last_name': 'Rider',
            'email': 'new@rider.com',
            'bike_model': 'Royal Enfield Classic 350',
            'city': 'Pune',
            'phone_number': '9876543210',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='newrider')
        self.assertEqual(user.profile.bike_model, 'Royal Enfield Classic 350')
        self.assertEqual(user.profile.city, 'Pune')
