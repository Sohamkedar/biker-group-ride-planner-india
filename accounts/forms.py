from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import RiderProfile

class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, help_text="Your first name (e.g. Rahul)")
    last_name = forms.CharField(max_length=30, required=False, help_text="Your last name (e.g. Sharma)")
    email = forms.EmailField(required=True, help_text="Your email address")
    bike_model = forms.CharField(max_length=100, required=False, help_text="What motorcycle do you ride? (e.g. Royal Enfield Hunter 350)")
    city = forms.CharField(max_length=100, required=False, help_text="Your current city (e.g. Pune)")
    phone_number = forms.CharField(max_length=20, required=False, help_text="Your mobile number")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile = user.profile
            profile.bike_model = self.cleaned_data.get('bike_model', '')
            profile.city = self.cleaned_data.get('city', '')
            profile.phone_number = self.cleaned_data.get('phone_number', '')
            profile.save()
        return user


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')


class RiderProfileForm(forms.ModelForm):
    class Meta:
        model = RiderProfile
        fields = ('bike_model', 'city', 'phone_number', 'profile_pic')
        labels = {
            'bike_model': 'Motorcycle Model',
            'city': 'Home City',
            'phone_number': 'Phone Number',
            'profile_pic': 'Profile Picture',
        }
        help_texts = {
            'bike_model': 'e.g., Royal Enfield Classic 350, KTM Duke 390, Honda H\'ness CB350',
            'city': 'e.g., Pune, Mumbai, Nashik',
            'phone_number': 'For group ride coordination',
        }
