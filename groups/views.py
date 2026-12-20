from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import BikerGroup, GroupMembership
from .forms import BikerGroupForm

def group_list_view(request):
    query = request.GET.get('q', '').strip()
    groups = BikerGroup.objects.all()
    
    if query:
        groups = groups.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
        
    context = {
        'groups': groups,
        'search_query': query,
    }
    return render(request, 'groups/group_list.html', context)


def group_detail_view(request, group_id):
    group = get_object_or_404(BikerGroup, id=group_id)
    memberships = group.memberships.select_related('user', 'user__profile').all()
    upcoming_rides = group.rides.filter(status='upcoming').order_by('start_datetime')
    past_rides = group.rides.exclude(status='upcoming').order_by('-start_datetime')[:5]
    
    # Check if logged in user is a member
    is_member = False
    user_role = None
    if request.user.is_authenticated:
        membership = memberships.filter(user=request.user).first()
        if membership:
            is_member = True
            user_role = membership.role

    context = {
        'group': group,
        'memberships': memberships,
        'upcoming_rides': upcoming_rides,
        'past_rides': past_rides,
        'is_member': is_member,
        'user_role': user_role,
        'total_members': memberships.count(),
    }
    return render(request, 'groups/group_detail.html', context)


@login_required
def group_create_view(request):
    if request.method == 'POST':
        form = BikerGroupForm(request.POST, request.FILES)
        if form.is_valid():
            group = form.save(commit=False)
            group.created_by = request.user
            group.save()
            
            # Automatically add creator as group admin member
            GroupMembership.objects.create(group=group, user=request.user, role='admin')
            
            messages.success(request, f"Awesome! Your biker group '{group.name}' has been created 🎉")
            return redirect('group_detail', group_id=group.id)
        else:
            messages.error(request, "Please fix the errors in the form.")
    else:
        form = BikerGroupForm()
        
    return render(request, 'groups/group_form.html', {'form': form})


@login_required
def group_join_leave_view(request, group_id):
    group = get_object_or_404(BikerGroup, id=group_id)
    membership = GroupMembership.objects.filter(group=group, user=request.user).first()
    
    if membership:
        # User is already member -> Leave group
        if group.created_by == request.user and group.memberships.filter(role='admin').count() <= 1:
            messages.warning(request, "As the creator and sole admin, you cannot leave the group. You can transfer leadership or delete the group.")
        else:
            membership.delete()
            messages.info(request, f"You have left '{group.name}'. You can rejoin anytime!")
    else:
        # Join group
        GroupMembership.objects.create(group=group, user=request.user, role='member')
        messages.success(request, f"Welcome to '{group.name}'! 🏍️ You are now a group member.")
        
    return redirect('group_detail', group_id=group.id)
