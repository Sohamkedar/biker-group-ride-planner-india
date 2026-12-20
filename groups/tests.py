from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from groups.models import BikerGroup, GroupMembership

class GroupsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='groupadmin', password='password123')
        self.client.login(username='groupadmin', password='password123')

    def test_group_creation_sets_admin_role(self):
        response = self.client.post(reverse('group_create'), {
            'name': 'Pune Cruisers',
            'description': 'A awesome Pune biker club.',
        })
        self.assertEqual(response.status_code, 302)
        group = BikerGroup.objects.get(name='Pune Cruisers')
        membership = GroupMembership.objects.get(group=group, user=self.user)
        self.assertEqual(membership.role, 'admin')

    def test_group_join_leave(self):
        other_user = User.objects.create_user(username='otherrider', password='password123')
        group = BikerGroup.objects.create(name='Mumbai Riders', description='Mumbai club', created_by=self.user)
        GroupMembership.objects.create(group=group, user=self.user, role='admin')

        # other_user joins
        self.client.login(username='otherrider', password='password123')
        response = self.client.post(reverse('group_join_leave', args=[group.id]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(GroupMembership.objects.filter(group=group, user=other_user).exists())

        # other_user leaves
        response = self.client.post(reverse('group_join_leave', args=[group.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(GroupMembership.objects.filter(group=group, user=other_user).exists())
