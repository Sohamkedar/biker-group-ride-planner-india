import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from .models import Ride, RSVP
from .forms import RideForm
from groups.models import BikerGroup, GroupMembership

def ride_list_view(request):
    status_filter = request.GET.get('status', 'upcoming')
    query = request.GET.get('q', '').strip()
    
    rides = Ride.objects.select_related('group', 'created_by').all()
    
    if status_filter in ['upcoming', 'completed', 'cancelled']:
        rides = rides.filter(status=status_filter)
        
    if query:
        rides = rides.filter(
            Q(title__icontains=query) |
            Q(start_location__icontains=query) |
            Q(end_location__icontains=query) |
            Q(group__name__icontains=query)
        )
        
    context = {
        'rides': rides,
        'current_status': status_filter,
        'search_query': query,
    }
    return render(request, 'rides/ride_list.html', context)


def ride_detail_view(request, ride_id):
    ride = get_object_or_404(Ride.objects.select_related('group', 'created_by'), id=ride_id)
    rsvps = ride.rsvps.select_related('user', 'user__profile').all()
    
    going_rsvps = rsvps.filter(status='going')
    maybe_rsvps = rsvps.filter(status='maybe')
    not_going_rsvps = rsvps.filter(status='not_going')
    
    user_rsvp_status = None
    is_group_member = False
    is_creator_or_admin = False
    
    if request.user.is_authenticated:
        user_rsvp = rsvps.filter(user=request.user).first()
        if user_rsvp:
            user_rsvp_status = user_rsvp.status
            
        # Check group membership if a group is attached
        if ride.group:
            membership = GroupMembership.objects.filter(group=ride.group, user=request.user).first()
            if membership:
                is_group_member = True
                if membership.role == 'admin' or ride.created_by == request.user or request.user.is_staff:
                    is_creator_or_admin = True
        else:
            is_group_member = True
            if ride.created_by == request.user or request.user.is_staff:
                is_creator_or_admin = True
    
    context = {
        'ride': ride,
        'going_rsvps': going_rsvps,
        'maybe_rsvps': maybe_rsvps,
        'not_going_rsvps': not_going_rsvps,
        'user_rsvp_status': user_rsvp_status,
        'is_group_member': is_group_member,
        'is_creator_or_admin': is_creator_or_admin,
    }
    return render(request, 'rides/ride_detail.html', context)


@login_required
def ride_create_view(request):
    group_id = request.GET.get('group')
    initial_data = {}
    if group_id:
        group = get_object_or_404(BikerGroup, id=group_id)
        initial_data['group'] = group
        
    if request.method == 'POST':
        form = RideForm(request.POST, user=request.user)
        if form.is_valid():
            ride = form.save(commit=False)
            ride.created_by = request.user
            
            # Check if user belongs to the selected group (if group is chosen)
            if ride.group and not GroupMembership.objects.filter(group=ride.group, user=request.user).exists() and not request.user.is_superuser:
                messages.error(request, "You must join this biker group before planning a ride under it!")
                return render(request, 'rides/ride_form.html', {'form': form})
                
            ride.save()
            # Auto-RSVP creator as going
            RSVP.objects.create(ride=ride, user=request.user, status='going')
            
            messages.success(request, f"Ride '{ride.title}' created successfully! Get your helmet ready 🏍️")
            return redirect('ride_detail', ride_id=ride.id)
        else:
            messages.error(request, "Please check the errors in your ride form.")
    else:
        form = RideForm(initial=initial_data, user=request.user)
        
    return render(request, 'rides/ride_form.html', {'form': form})


@login_required
def ride_edit_view(request, ride_id):
    ride = get_object_or_404(Ride, id=ride_id)
    
    # Permission check: creator or staff or group admin
    is_admin = False
    if ride.group:
        membership = GroupMembership.objects.filter(group=ride.group, user=request.user).first()
        is_admin = membership and membership.role == 'admin'
    if ride.created_by != request.user and not is_admin and not request.user.is_staff:
        messages.error(request, "You do not have permission to edit this ride.")
        return redirect('ride_detail', ride_id=ride.id)
        
    if request.method == 'POST':
        form = RideForm(request.POST, instance=ride, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Ride details updated successfully!")
            return redirect('ride_detail', ride_id=ride.id)
    else:
        form = RideForm(instance=ride, user=request.user)
        
    return render(request, 'rides/ride_form.html', {'form': form, 'is_edit': True, 'ride': ride})


@login_required
def ride_cancel_view(request, ride_id):
    ride = get_object_or_404(Ride, id=ride_id)
    
    is_admin = False
    if ride.group:
        membership = GroupMembership.objects.filter(group=ride.group, user=request.user).first()
        is_admin = membership and membership.role == 'admin'
    if ride.created_by != request.user and not is_admin and not request.user.is_staff:
        messages.error(request, "You do not have permission to cancel this ride.")
        return redirect('ride_detail', ride_id=ride.id)
        
    if request.method == 'POST':
        ride.status = 'cancelled'
        ride.save()
        messages.warning(request, f"Ride '{ride.title}' has been cancelled.")
        return redirect('ride_detail', ride_id=ride.id)
        
    return render(request, 'rides/ride_confirm_cancel.html', {'ride': ride})


@login_required
def rsvp_toggle_view(request, ride_id):
    ride = get_object_or_404(Ride, id=ride_id)
    
    # Determine new status from request
    if request.content_type == 'application/json':
        data = json.loads(request.body)
        new_status = data.get('status')
    else:
        new_status = request.POST.get('status')
        
    if new_status not in ['going', 'maybe', 'not_going']:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.content_type == 'application/json':
            return JsonResponse({'success': False, 'error': 'Invalid status'}, status=400)
        messages.error(request, "Invalid RSVP selection.")
        return redirect('ride_detail', ride_id=ride.id)

    # Check max riders if marking going and wasn't going before
    existing_rsvp = RSVP.objects.filter(ride=ride, user=request.user).first()
    if new_status == 'going' and (not existing_rsvp or existing_rsvp.status != 'going'):
        if ride.is_full:
            error_msg = "Sorry, this ride has reached its maximum rider limit!"
            if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.content_type == 'application/json':
                return JsonResponse({'success': False, 'error': error_msg}, status=400)
            messages.error(request, error_msg)
            return redirect('ride_detail', ride_id=ride.id)

    if existing_rsvp:
        existing_rsvp.status = new_status
        existing_rsvp.save()
    else:
        RSVP.objects.create(ride=ride, user=request.user, status=new_status)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.content_type == 'application/json':
        return JsonResponse({
            'success': True,
            'status': new_status,
            'going_count': ride.going_count,
            'maybe_count': ride.maybe_count,
            'not_going_count': ride.not_going_count,
        })
        
    messages.success(request, f"Your RSVP has been updated to '{new_status.replace('_', ' ').capitalize()}'!")
    return redirect('ride_detail', ride_id=ride.id)
