from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.db.models import Count, Q
from django.contrib.auth.models import User
from django.utils import timezone
import datetime
from groups.models import BikerGroup, GroupMembership
from rides.models import Ride, RSVP

@login_required
def rider_panel_overview(request):
    user = request.user
    
    # RSVPs for this user
    user_rsvps = RSVP.objects.filter(user=user).select_related('ride', 'ride__group', 'ride__created_by')
    upcoming_rsvps = user_rsvps.filter(ride__status='upcoming', status='going')
    
    # Rides created by user (public or group rides)
    created_rides = Ride.objects.filter(created_by=user).select_related('group')
    
    # User's groups with annotated stats
    user_memberships = GroupMembership.objects.filter(user=user).select_related('group')
    user_groups = []
    for membership in user_memberships:
        group = membership.group
        members_count = GroupMembership.objects.filter(group=group).count()
        rides_count = Ride.objects.filter(group=group).count()
        upcoming_group_rides = Ride.objects.filter(group=group, status='upcoming').count()
        user_groups.append({
            'group': group,
            'role': membership.role,
            'joined_at': membership.joined_at,
            'members_count': members_count,
            'rides_count': rides_count,
            'upcoming_rides_count': upcoming_group_rides,
        })

    context = {
        'user': user,
        'upcoming_rsvps': upcoming_rsvps,
        'created_rides': created_rides,
        'user_groups': user_groups,
        'total_rsvps_count': user_rsvps.count(),
        'total_created_rides_count': created_rides.count(),
        'total_groups_count': len(user_groups),
    }
    return render(request, 'dashboard/rider_panel.html', context)


@staff_member_required(login_url='login')
def staff_dashboard_overview(request):
    # Overall summary metrics
    total_users = User.objects.count()
    total_groups = BikerGroup.objects.count()
    total_rides = Ride.objects.count()
    total_rsvps = RSVP.objects.count()
    
    rides_upcoming = Ride.objects.filter(status='upcoming').count()
    rides_completed = Ride.objects.filter(status='completed').count()
    rides_cancelled = Ride.objects.filter(status='cancelled').count()
    
    # Detailed Table 1: Rides with annotated RSVP counts per status
    rides_table = Ride.objects.select_related('group', 'created_by').annotate(
        count_going=Count('rsvps', filter=Q(rsvps__status='going')),
        count_maybe=Count('rsvps', filter=Q(rsvps__status='maybe')),
        count_not_going=Count('rsvps', filter=Q(rsvps__status='not_going')),
        count_total=Count('rsvps')
    ).order_by('-created_at')
    
    # Detailed Table 2: Per-user activity metrics
    users_activity = User.objects.annotate(
        created_rides_count=Count('created_rides', distinct=True),
        groups_joined_count=Count('group_memberships', distinct=True),
        rsvps_count=Count('rsvps', distinct=True)
    ).order_by('-date_joined')
    
    context = {
        'total_users': total_users,
        'total_groups': total_groups,
        'total_rides': total_rides,
        'total_rsvps': total_rsvps,
        'rides_upcoming': rides_upcoming,
        'rides_completed': rides_completed,
        'rides_cancelled': rides_cancelled,
        'rides_table': rides_table,
        'users_activity': users_activity,
    }
    return render(request, 'dashboard/overview.html', context)


@staff_member_required(login_url='login')
def dashboard_chart_data(request):
    # Chart 1: Rides Status Distribution
    status_counts = {
        'Upcoming': Ride.objects.filter(status='upcoming').count(),
        'Completed': Ride.objects.filter(status='completed').count(),
        'Cancelled': Ride.objects.filter(status='cancelled').count(),
    }
    
    # Chart 2: Monthly Rides Created (Last 6 Months)
    today = timezone.now().date()
    months_labels = []
    monthly_rides_data = []
    monthly_users_data = []
    
    for i in range(5, -1, -1):
        # Calculate year and month for 6 months back
        month_date = today.replace(day=1) - datetime.timedelta(days=i*30)
        m_start = month_date.replace(day=1)
        # next month start
        if m_start.month == 12:
            m_end = m_start.replace(year=m_start.year+1, month=1)
        else:
            m_end = m_start.replace(month=m_start.month+1)
            
        month_label = m_start.strftime('%b %Y')
        months_labels.append(month_label)
        
        ride_cnt = Ride.objects.filter(created_at__gte=m_start, created_at__lt=m_end).count()
        user_cnt = User.objects.filter(date_joined__gte=m_start, date_joined__lt=m_end).count()
        
        monthly_rides_data.append(ride_cnt)
        monthly_users_data.append(user_cnt)
        
    data = {
        'status_labels': list(status_counts.keys()),
        'status_data': list(status_counts.values()),
        'months_labels': months_labels,
        'monthly_rides': monthly_rides_data,
        'monthly_users': monthly_users_data,
    }
    return JsonResponse(data)
