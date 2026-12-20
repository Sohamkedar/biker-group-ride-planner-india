from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class RiderProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bike_model = models.CharField(max_length=100, blank=True, help_text="e.g. Royal Enfield Classic 350, KTM Duke 390")
    phone_number = models.CharField(max_length=20, blank=True, help_text="Rider contact number")
    city = models.CharField(max_length=100, blank=True, help_text="e.g. Pune, Mumbai, Nashik")
    profile_pic = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    date_joined_platform = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s Profile ({self.city or 'Rider'})"

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        RiderProfile.objects.create(user=instance)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()
