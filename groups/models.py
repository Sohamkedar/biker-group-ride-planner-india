from django.db import models
from django.contrib.auth.models import User

class BikerGroup(models.Model):
    name = models.CharField(max_length=150, help_text="e.g. Pune Pistons MC, Sahyadri Cruisers")
    description = models.TextField(help_text="Tell riders what your group is about and what kind of rides you do!")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_groups')
    cover_image = models.ImageField(upload_to='group_covers/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def member_count(self):
        return self.memberships.count()


class GroupMembership(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Group Admin'),
        ('member', 'Member'),
    ]

    group = models.ForeignKey(BikerGroup, on_delete=models.CASCADE, related_name='memberships')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='group_memberships')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('group', 'user')
        ordering = ['-joined_at']

    def __str__(self):
        return f"{self.user.username} - {self.group.name} ({self.role})"
