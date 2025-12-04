"""
Django management command to seed the database with demo data.

This command creates:
- Demo admin account (admin@example.com / admin123)
- Demo regular user (user@example.com / user123)
- 20+ demo resources across different categories
- Sample reports (some anonymous, some authenticated)
- Geographic diversity in resources
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from authentication.models import User
from resources.models import Resource
from reports.models import Report


class Command(BaseCommand):
    help = 'Populate database with demo data for development and testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing demo data before seeding',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting database seeding...'))
        
        if options['clear']:
            self.stdout.write('Clearing existing demo data...')
            self._clear_demo_data()
        
        with transaction.atomic():
            # Create users
            admin_user, regular_user = self._create_users()
            
            # Create resources
            resources = self._create_resources()
            
            # Create reports
            self._create_reports(admin_user, regular_user)
        
        self.stdout.write(self.style.SUCCESS(
            f'\n✓ Database seeded successfully!'
            f'\n  - Created 2 users'
            f'\n  - Created {len(resources)} resources'
            f'\n  - Created sample reports'
            f'\n\nDemo Accounts:'
            f'\n  Admin: admin@example.com / admin123'
            f'\n  User:  user@example.com / user123'
        ))

    def _clear_demo_data(self):
        """Clear existing demo data."""
        User.objects.filter(email__in=['admin@example.com', 'user@example.com']).delete()
        Resource.objects.all().delete()
        Report.objects.all().delete()
        self.stdout.write(self.style.WARNING('Demo data cleared.'))

    def _create_users(self):
        """Create demo admin and regular user accounts."""
        self.stdout.write('Creating demo users...')
        
        # Create admin user
        admin_user, created = User.objects.get_or_create(
            email='admin@example.com',
            defaults={
                'username': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True,
                'is_admin': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('  ✓ Admin user created'))
        else:
            self.stdout.write(self.style.WARNING('  - Admin user already exists'))
        
        # Create regular user
        regular_user, created = User.objects.get_or_create(
            email='user@example.com',
            defaults={
                'username': 'user@example.com',
                'is_staff': False,
                'is_superuser': False,
                'is_admin': False,
            }
        )
        if created:
            regular_user.set_password('user123')
            regular_user.save()
            self.stdout.write(self.style.SUCCESS('  ✓ Regular user created'))
        else:
            self.stdout.write(self.style.WARNING('  - Regular user already exists'))
        
        return admin_user, regular_user

    def _create_resources(self):
        """Create demo resources with geographic diversity."""
        self.stdout.write('Creating demo resources...')
        
        resources_data = [
            # Shelters - Various US cities
            {
                'name': 'Safe Haven Shelter',
                'category': 'shelter',
                'address': '123 Main St, New York, NY 10001',
                'lat': 40.7589,
                'lng': -73.9851,
                'phone': '+1-212-555-0101',
                'website': 'https://safehavenshelter.org',
                'languages': ['English', 'Spanish', 'Mandarin']
            },
            {
                'name': 'Hope House Emergency Shelter',
                'category': 'shelter',
                'address': '456 Oak Ave, Los Angeles, CA 90012',
                'lat': 34.0522,
                'lng': -118.2437,
                'phone': '+1-213-555-0102',
                'website': 'https://hopehouse.org',
                'languages': ['English', 'Spanish', 'Korean']
            },
            {
                'name': 'Sunrise Shelter',
                'category': 'shelter',
                'address': '789 Elm St, Chicago, IL 60601',
                'lat': 41.8781,
                'lng': -87.6298,
                'phone': '+1-312-555-0103',
                'website': 'https://sunriseshelter.org',
                'languages': ['English', 'Polish', 'Spanish']
            },
            
            # Counseling Services
            {
                'name': 'Healing Hearts Counseling Center',
                'category': 'counseling',
                'address': '321 Therapy Lane, Seattle, WA 98101',
                'lat': 47.6062,
                'lng': -122.3321,
                'phone': '+1-206-555-0201',
                'website': 'https://healinghearts.org',
                'languages': ['English', 'Vietnamese', 'Tagalog']
            },
            {
                'name': 'Mindful Recovery Center',
                'category': 'counseling',
                'address': '654 Wellness Blvd, Austin, TX 78701',
                'lat': 30.2672,
                'lng': -97.7431,
                'phone': '+1-512-555-0202',
                'website': 'https://mindfulrecovery.org',
                'languages': ['English', 'Spanish']
            },
            {
                'name': 'Compassionate Care Therapy',
                'category': 'counseling',
                'address': '987 Peace St, Boston, MA 02101',
                'lat': 42.3601,
                'lng': -71.0589,
                'phone': '+1-617-555-0203',
                'website': 'https://compassionatecare.org',
                'languages': ['English', 'Portuguese', 'Haitian Creole']
            },
            
            # Legal Services
            {
                'name': 'Justice for All Legal Aid',
                'category': 'legal',
                'address': '111 Court St, San Francisco, CA 94102',
                'lat': 37.7749,
                'lng': -122.4194,
                'phone': '+1-415-555-0301',
                'website': 'https://justiceforall.org',
                'languages': ['English', 'Spanish', 'Mandarin', 'Cantonese']
            },
            {
                'name': 'Survivor Rights Legal Center',
                'category': 'legal',
                'address': '222 Justice Ave, Washington, DC 20001',
                'lat': 38.9072,
                'lng': -77.0369,
                'phone': '+1-202-555-0302',
                'website': 'https://survivorrights.org',
                'languages': ['English', 'Spanish', 'Amharic']
            },
            {
                'name': 'Pro Bono Legal Services',
                'category': 'legal',
                'address': '333 Law Blvd, Miami, FL 33101',
                'lat': 25.7617,
                'lng': -80.1918,
                'phone': '+1-305-555-0303',
                'website': 'https://probonoservices.org',
                'languages': ['English', 'Spanish', 'Haitian Creole']
            },
            
            # Hotlines
            {
                'name': 'National Crisis Hotline',
                'category': 'hotline',
                'address': 'Available Nationwide',
                'lat': 39.8283,
                'lng': -98.5795,
                'phone': '1-800-555-HELP',
                'website': 'https://crisishotline.org',
                'languages': ['English', 'Spanish', '170+ languages via interpreter']
            },
            {
                'name': '24/7 Support Line',
                'category': 'hotline',
                'address': 'Available Nationwide',
                'lat': 39.8283,
                'lng': -98.5795,
                'phone': '1-888-555-SAFE',
                'website': 'https://247support.org',
                'languages': ['English', 'Spanish']
            },
            
            # Medical Services
            {
                'name': 'Trauma Recovery Medical Center',
                'category': 'medical',
                'address': '444 Health Plaza, Denver, CO 80201',
                'lat': 39.7392,
                'lng': -104.9903,
                'phone': '+1-303-555-0401',
                'website': 'https://traumarecovery.org',
                'languages': ['English', 'Spanish']
            },
            {
                'name': 'Survivor Health Clinic',
                'category': 'medical',
                'address': '555 Care Dr, Portland, OR 97201',
                'lat': 45.5152,
                'lng': -122.6784,
                'phone': '+1-503-555-0402',
                'website': 'https://survivorhealth.org',
                'languages': ['English', 'Spanish', 'Russian']
            },
            {
                'name': 'Healing Hands Medical Services',
                'category': 'medical',
                'address': '666 Wellness Way, Atlanta, GA 30301',
                'lat': 33.7490,
                'lng': -84.3880,
                'phone': '+1-404-555-0403',
                'website': 'https://healinghands.org',
                'languages': ['English', 'Spanish', 'Vietnamese']
            },
            
            # Support Groups
            {
                'name': 'Survivors Together Support Group',
                'category': 'support_group',
                'address': '777 Community Center, Philadelphia, PA 19101',
                'lat': 39.9526,
                'lng': -75.1652,
                'phone': '+1-215-555-0501',
                'website': 'https://survivorstogether.org',
                'languages': ['English', 'Spanish']
            },
            {
                'name': 'Healing Circle',
                'category': 'support_group',
                'address': '888 Unity St, Phoenix, AZ 85001',
                'lat': 33.4484,
                'lng': -112.0740,
                'phone': '+1-602-555-0502',
                'website': 'https://healingcircle.org',
                'languages': ['English', 'Spanish', 'Navajo']
            },
            {
                'name': 'Empowerment Group',
                'category': 'support_group',
                'address': '999 Strength Ave, Minneapolis, MN 55401',
                'lat': 44.9778,
                'lng': -93.2650,
                'phone': '+1-612-555-0503',
                'website': 'https://empowermentgroup.org',
                'languages': ['English', 'Somali', 'Hmong']
            },
            
            # Housing Assistance
            {
                'name': 'Safe Housing Initiative',
                'category': 'housing',
                'address': '1010 Home St, San Diego, CA 92101',
                'lat': 32.7157,
                'lng': -117.1611,
                'phone': '+1-619-555-0601',
                'website': 'https://safehousing.org',
                'languages': ['English', 'Spanish', 'Tagalog']
            },
            {
                'name': 'Transitional Living Program',
                'category': 'housing',
                'address': '1111 Transition Blvd, Detroit, MI 48201',
                'lat': 42.3314,
                'lng': -83.0458,
                'phone': '+1-313-555-0602',
                'website': 'https://transitionalliving.org',
                'languages': ['English', 'Arabic']
            },
            
            # Financial Assistance
            {
                'name': 'Emergency Financial Aid',
                'category': 'financial',
                'address': '1212 Support Ave, Houston, TX 77001',
                'lat': 29.7604,
                'lng': -95.3698,
                'phone': '+1-713-555-0701',
                'website': 'https://emergencyaid.org',
                'languages': ['English', 'Spanish', 'Vietnamese']
            },
            {
                'name': 'Survivor Financial Services',
                'category': 'financial',
                'address': '1313 Relief St, Las Vegas, NV 89101',
                'lat': 36.1699,
                'lng': -115.1398,
                'phone': '+1-702-555-0702',
                'website': 'https://survivorfinancial.org',
                'languages': ['English', 'Spanish', 'Tagalog']
            },
            
            # Employment Services
            {
                'name': 'Career Pathways for Survivors',
                'category': 'employment',
                'address': '1414 Work Plaza, Nashville, TN 37201',
                'lat': 36.1627,
                'lng': -86.7816,
                'phone': '+1-615-555-0801',
                'website': 'https://careerpathways.org',
                'languages': ['English', 'Spanish']
            },
            {
                'name': 'Job Training Center',
                'category': 'employment',
                'address': '1515 Skills Blvd, Charlotte, NC 28201',
                'lat': 35.2271,
                'lng': -80.8431,
                'phone': '+1-704-555-0802',
                'website': 'https://jobtraining.org',
                'languages': ['English', 'Spanish']
            },
        ]
        
        created_resources = []
        for resource_data in resources_data:
            resource, created = Resource.objects.get_or_create(
                name=resource_data['name'],
                defaults=resource_data
            )
            if created:
                created_resources.append(resource)
        
        self.stdout.write(self.style.SUCCESS(
            f'  ✓ Created {len(created_resources)} resources'
        ))
        
        return created_resources

    def _create_reports(self, admin_user, regular_user):
        """Create sample reports (some anonymous, some authenticated)."""
        self.stdout.write('Creating sample reports...')
        
        reports_data = [
            # Anonymous reports
            {
                'user': None,
                'title': 'Incident at Downtown Area',
                'description': 'Witnessed concerning behavior near the transit station. '
                              'Multiple individuals were involved. Occurred around 8 PM.',
                'location': 'Downtown Transit Station',
                'tags': ['public_space', 'evening', 'witnessed']
            },
            {
                'user': None,
                'title': 'Safety Concern in Parking Garage',
                'description': 'Felt unsafe in the parking garage due to poor lighting '
                              'and isolated location. Would like to report this concern.',
                'location': 'City Center Parking Garage',
                'tags': ['parking', 'lighting', 'safety_concern']
            },
            {
                'user': None,
                'title': 'Harassment on Public Transportation',
                'description': 'Experienced verbal harassment while riding the bus. '
                              'Other passengers witnessed but did not intervene.',
                'location': 'Bus Route 42',
                'tags': ['public_transport', 'harassment', 'verbal']
            },
            
            # Authenticated reports
            {
                'user': regular_user,
                'title': 'Workplace Incident',
                'description': 'Experienced inappropriate behavior from a colleague. '
                              'This has been ongoing for several weeks. Seeking guidance '
                              'on next steps.',
                'location': 'Office Building, 5th Floor',
                'tags': ['workplace', 'ongoing', 'colleague']
            },
            {
                'user': regular_user,
                'title': 'Online Harassment',
                'description': 'Receiving threatening messages through social media. '
                              'Have screenshots saved. Concerned about escalation.',
                'location': 'Online',
                'tags': ['online', 'threats', 'social_media']
            },
            {
                'user': regular_user,
                'title': 'Neighborhood Safety Issue',
                'description': 'Noticed suspicious activity in the neighborhood. '
                              'Multiple residents have expressed similar concerns.',
                'location': 'Residential Area, Oak Street',
                'tags': ['neighborhood', 'suspicious_activity', 'community']
            },
        ]
        
        created_count = 0
        for report_data in reports_data:
            report, created = Report.objects.get_or_create(
                title=report_data['title'],
                defaults=report_data
            )
            if created:
                created_count += 1
        
        # Mark one report as reviewed by admin
        if created_count > 0:
            first_report = Report.objects.first()
            if first_report and not first_report.reviewed_by:
                first_report.reviewed_by = admin_user
                first_report.save()
        
        self.stdout.write(self.style.SUCCESS(
            f'  ✓ Created {created_count} sample reports'
        ))
