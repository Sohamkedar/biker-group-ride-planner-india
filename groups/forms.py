from django import forms
from .models import BikerGroup

class BikerGroupForm(forms.ModelForm):
    class Meta:
        model = BikerGroup
        fields = ('name', 'description', 'cover_image')
        labels = {
            'name': 'Group Name',
            'description': 'About the Riding Group',
            'cover_image': 'Group Banner / Cover Image (Optional)',
        }
        help_texts = {
            'name': 'Choose a friendly, memorable group name (e.g. Pune Pistons MC, Sahyadri Cruisers)',
            'description': 'Describe your group, riding style, weekend rides, and meeting spots!',
            'cover_image': 'Upload a cool picture of your bikes or group rides',
        }
