from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

class StaffDashboardTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(username='staffmember', password='password123', is_staff=True)
        self.normal_user = User.objects.create_user(username='normalrider', password='password123', is_staff=False)

    def test_staff_dashboard_access_forbids_normal_user(self):
        self.client.login(username='normalrider', password='password123')
        response = self.client.get(reverse('staff_dashboard'))
        self.assertEqual(response.status_code, 302) # Redirects to login

    def test_staff_dashboard_access_allowed_for_staff(self):
        self.client.login(username='staffmember', password='password123')
        response = self.client.get(reverse('staff_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Staff Control Panel')

    def test_dashboard_chart_data_api(self):
        self.client.login(username='staffmember', password='password123')
        response = self.client.get(reverse('dashboard_chart_data'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('status_labels', data)
        self.assertIn('monthly_rides', data)
