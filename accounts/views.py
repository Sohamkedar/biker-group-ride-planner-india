from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .forms import SignUpForm, UserEditForm, RiderProfileForm
from .models import RiderProfile

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to Biker Group Ride Planner, {user.first_name or user.username}! Happy riding 🏍️")
            return redirect('home')
        else:
            messages.error(request, "Please correct the errors below to complete your registration.")
    else:
        form = SignUpForm()
    
    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def profile_detail_view(request, username=None):
    if username:
        user_obj = get_object_or_404(User, username=username)
    else:
        user_obj = request.user
        
    profile = get_object_or_404(RiderProfile, user=user_obj)
    
    # User's group memberships and rides
    joined_memberships = user_obj.group_memberships.select_related('group').all()
    created_rides = user_obj.created_rides.select_related('group').order_by('-start_datetime')[:5]
    user_rsvps = user_obj.rsvps.select_related('ride', 'ride__group').order_by('-responded_at')[:5]
    
    context = {
        'profile_user': user_obj,
        'profile': profile,
        'joined_memberships': joined_memberships,
        'created_rides': created_rides,
        'user_rsvps': user_rsvps,
        'is_own_profile': (request.user == user_obj)
    }
    return render(request, 'accounts/profile_detail.html', context)


@login_required
def profile_edit_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        user_form = UserEditForm(request.POST, instance=request.user)
        profile_form = RiderProfileForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Your rider profile has been updated successfully!")
            return redirect('profile_detail')
        else:
            messages.error(request, "Failed to update profile. Please check the form errors.")
    else:
        user_form = UserEditForm(instance=request.user)
        profile_form = RiderProfileForm(instance=profile)
        
    return render(request, 'accounts/profile_edit.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })
