from django.shortcuts import render
from groups.models import BikerGroup
from rides.models import Ride
from django.contrib.auth.models import User

def home_view(request):
    upcoming_rides = Ride.objects.filter(status='upcoming').select_related('group', 'created_by').order_by('start_datetime')[:6]
    featured_groups = BikerGroup.objects.all().order_by('-created_at')[:6]
    
    total_riders = User.objects.count()
    total_groups = BikerGroup.objects.count()
    total_rides = Ride.objects.count()
    
    context = {
        'upcoming_rides': upcoming_rides,
        'featured_groups': featured_groups,
        'total_riders': total_riders,
        'total_groups': total_groups,
        'total_rides': total_rides,
    }
    return render(request, 'home.html', context)
