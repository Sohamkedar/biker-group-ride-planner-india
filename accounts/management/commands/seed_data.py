import datetime
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from accounts.models import RiderProfile
from groups.models import BikerGroup, GroupMembership
from rides.models import Ride, RSVP

class Command(BaseCommand):
    help = 'Seeds database with realistic Indian biker users, groups, rides, and RSVPs.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS("Starting database seeding..."))

        # 1. Create Superuser / Admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@bikerplanner.in',
                'first_name': 'System',
                'last_name': 'Admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            profile = admin_user.profile
            profile.bike_model = 'Triumph Tiger 900'
            profile.city = 'Pune'
            profile.phone_number = '+91 98765 43210'
            profile.save()
            self.stdout.write("Created superuser: admin / admin123")

        # 2. Create Staff user
        staff_user, created = User.objects.get_or_create(
            username='staff',
            defaults={
                'email': 'staff@bikerplanner.in',
                'first_name': 'Staff',
                'last_name': 'Coordinator',
                'is_staff': True,
                'is_superuser': False,
            }
        )
        if created:
            staff_user.set_password('staff123')
            staff_user.save()
            profile = staff_user.profile
            profile.bike_model = 'BMW F850 GS'
            profile.city = 'Mumbai'
            profile.phone_number = '+91 98123 45678'
            profile.save()
            self.stdout.write("Created staff user: staff / staff123")

        # 3. Create Regular Biker Users
        riders_data = [
            {'username': 'rahul_biker', 'first_name': 'Rahul', 'last_name': 'Sharma', 'email': 'rahul@gmail.com', 'bike': 'Royal Enfield Classic 350', 'city': 'Pune'},
            {'username': 'priya_rider', 'first_name': 'Priya', 'last_name': 'Deshmukh', 'email': 'priya@gmail.com', 'bike': 'KTM Duke 390', 'city': 'Mumbai'},
            {'username': 'vikram_royalenfield', 'first_name': 'Vikram', 'last_name': 'Patil', 'email': 'vikram@gmail.com', 'bike': 'Royal Enfield Interceptor 650', 'city': 'Pune'},
            {'username': 'ananya_ktm', 'first_name': 'Ananya', 'last_name': 'Kulkarni', 'email': 'ananya@gmail.com', 'bike': 'Honda H\'ness CB350', 'city': 'Nashik'},
            {'username': 'rohit_highway', 'first_name': 'Rohit', 'last_name': 'Verma', 'email': 'rohit@gmail.com', 'bike': 'Jawa Perak', 'city': 'Lonavala'},
        ]

        rider_users = []
        for rdata in riders_data:
            u, c = User.objects.get_or_create(
                username=rdata['username'],
                defaults={
                    'email': rdata['email'],
                    'first_name': rdata['first_name'],
                    'last_name': rdata['last_name'],
                }
            )
            if c:
                u.set_password('biker123')
                u.save()
                p = u.profile
                p.bike_model = rdata['bike']
                p.city = rdata['city']
                p.save()
            rider_users.append(u)

        self.stdout.write(f"Created {len(rider_users)} rider accounts (password: biker123)")

        # 4. Create Biker Groups
        g1, _ = BikerGroup.objects.get_or_create(
            name='Pune Pistons MC',
            defaults={
                'description': 'Welcome to Pune Pistons! We are a passionate group of motorcycle riders based in Pune. We organize weekend morning breakfast rides, monsoon highway trips, and charity runs. All motorcycle brands welcome!',
                'created_by': rider_users[0],
            }
        )

        g2, _ = BikerGroup.objects.get_or_create(
            name='Sahyadri Highway Cruisers',
            defaults={
                'description': 'Riding through the majestic Western Ghats! Specializing in scenic ghat rides, Tamhini, Mahabaleshwar, and Konkan coastal highway runs.',
                'created_by': rider_users[2],
            }
        )

        g3, _ = BikerGroup.objects.get_or_create(
            name='Western Ghats Adventure Riders',
            defaults={
                'description': 'For adventure touring enthusiasts in Mumbai, Nashik, and Pune. We love twisty roads, hill station climbs, and long weekend rides.',
                'created_by': rider_users[1],
            }
        )

        groups = [g1, g2, g3]

        # Add Memberships
        for group in groups:
            # Creator as admin
            GroupMembership.objects.get_or_create(group=group, user=group.created_by, defaults={'role': 'admin'})
            # Other members
            for user in rider_users:
                if user != group.created_by:
                    GroupMembership.objects.get_or_create(group=group, user=user, defaults={'role': 'member'})

        self.stdout.write("Created 3 biker groups and populated memberships.")

        # 5. Create Rides
        now = timezone.now()
        rides_data = [
            {
                'group': g1,
                'title': 'Sunday Morning Breakfast Run to Lonavala',
                'created_by': rider_users[0],
                'start_location': 'Chandani Chowk, Pune',
                'end_location': 'Tiger Point, Lonavala',
                'meeting_point': 'Shell Petrol Pump, Baner Highway Exit',
                'route_description': 'Kickstart at 6:00 AM sharp! Cruising at a comfortable speed of 70-80 km/h via Old Mumbai-Pune Highway. Stop for famous Lonavala chikki and hot chai & poha at Tiger Point.',
                'start_datetime': now + datetime.timedelta(days=3, hours=2),
                'max_riders': 15,
                'status': 'upcoming'
            },
            {
                'group': g2,
                'title': 'Monsoon Curve Ride to Tamhini Ghat',
                'created_by': rider_users[2],
                'start_location': 'Paud Road, Kothrud, Pune',
                'end_location': 'Tamhini Ghat Viewpoint',
                'meeting_point': 'Pirangut Toll Plaza',
                'route_description': 'Ride through lush green valleys, waterfalls, and scenic twists. Helmets and proper riding jacket mandatory! Raincoats recommended. Breakfast stop at Mulshi dam viewpoint.',
                'start_datetime': now + datetime.timedelta(days=7, hours=1),
                'max_riders': 20,
                'status': 'upcoming'
            },
            {
                'group': g3,
                'title': 'Nashik Vineyard Highway Tour',
                'created_by': rider_users[1],
                'start_location': 'Thane Toll Naka, Mumbai',
                'end_location': 'Sula Vineyards, Nashik',
                'meeting_point': 'Food Hub, Asangaon Highway',
                'route_description': 'Smooth highway riding along NH 160 through Kasara Ghat. We will maintain single-lane group riding formation with lead and sweep riders.',
                'start_datetime': now + datetime.timedelta(days=12, hours=3),
                'max_riders': 10,
                'status': 'upcoming'
            },
            {
                'group': g1,
                'title': 'Past Independence Day Flag Ride',
                'created_by': rider_users[0],
                'start_location': 'Pune Railway Station',
                'end_location': 'Sinhagad Fort Base',
                'meeting_point': 'Swargate Chowk',
                'route_description': 'Annual flag hoisting ride up Sinhagad Fort roads. Covered 35 km with 25 bikes in formation.',
                'start_datetime': now - datetime.timedelta(days=14),
                'max_riders': 30,
                'status': 'completed'
            }
        ]

        rides = []
        for rdata in rides_data:
            r, _ = Ride.objects.get_or_create(
                title=rdata['title'],
                group=rdata['group'],
                defaults=rdata
            )
            rides.append(r)

        self.stdout.write("Created 4 realistic Indian rides.")

        # 6. Create RSVPs
        statuses = ['going', 'going', 'maybe', 'not_going']
        for idx, ride in enumerate(rides):
            for i, user in enumerate(rider_users):
                st = statuses[(idx + i) % len(statuses)]
                RSVP.objects.get_or_create(ride=ride, user=user, defaults={'status': st})

        self.stdout.write(self.style.SUCCESS("Database seeding completed successfully!"))
        self.stdout.write("Test Credentials:")
        self.stdout.write("  Admin: admin / admin123 (Staff & Superuser)")
        self.stdout.write("  Staff: staff / staff123 (Staff access only)")
        self.stdout.write("  Riders: rahul_biker, priya_rider, vikram_royalenfield (Password: biker123)")
