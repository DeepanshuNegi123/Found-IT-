from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from items.models import Category, CampusLocation, Item, PrivateDetail
from custody.models import Claim, HandoverRecord

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds database with demo categories, locations, users, and realistic lost/found items."

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Seeding FoundIt demonstration data..."))

        # 1. Create Categories
        categories_data = [
            ('Electronics', '💻', 'Laptops, smartphones, headphones, chargers'),
            ('IDs & Wallets', '💳', 'Student IDs, purses, wallets, driver licenses'),
            ('Keys & Access Cards', '🔑', 'Hostel keys, bike keys, RFID fobs'),
            ('Bags & Apparel', '🎒', 'Backpacks, jackets, umbrellas, bottles'),
            ('Books & Stationery', '📚', 'Textbooks, notebooks, calculators'),
        ]
        categories = {}
        for name, icon, desc in categories_data:
            cat, _ = Category.objects.get_or_create(name=name, defaults={'icon': icon, 'description': desc})
            categories[name] = cat

        # 2. Create Campus Locations
        locations_data = [
            ('Central Library', 'Academic North Zone'),
            ('Main Student Cafeteria', 'Campus Center'),
            ('Science Block B', 'Science & Engineering Zone'),
            ('Indoor Sports Complex', 'Recreation Zone'),
            ('Lecture Hall Complex 1', 'Main Academic Quad'),
        ]
        locations = {}
        for name, zone in locations_data:
            loc, _ = CampusLocation.objects.get_or_create(name=name, defaults={'building_zone': zone})
            locations[name] = loc

        # 3. Create Users
        # Admin
        admin_user, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@campus.edu',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
                'campus_id': 'ADMIN-001'
            }
        )
        admin_user.set_password('admin123')
        admin_user.save()

        # Security Officer
        officer, _ = User.objects.get_or_create(
            username='officer_smith',
            defaults={
                'email': 'security@campus.edu',
                'role': 'security',
                'is_staff': True,
                'campus_id': 'SEC-842',
                'phone': '+1-555-0199'
            }
        )
        officer.set_password('password123')
        officer.save()

        # Student Alice
        alice, _ = User.objects.get_or_create(
            username='alice',
            defaults={
                'email': 'alice@student.campus.edu',
                'role': 'student',
                'campus_id': 'STU-2024-001',
                'phone': '+1-555-0101'
            }
        )
        alice.set_password('password123')
        alice.save()

        # Student Bob
        bob, _ = User.objects.get_or_create(
            username='bob',
            defaults={
                'email': 'bob@student.campus.edu',
                'role': 'student',
                'campus_id': 'STU-2024-002',
                'phone': '+1-555-0102'
            }
        )
        bob.set_password('password123')
        bob.save()

        # 4. Create Sample Items & Private Details
        today = date.today()

        # Item 1: Found Laptop (by Alice)
        laptop_found, created = Item.objects.get_or_create(
            title="Navy Blue Dell Inspiron Laptop",
            defaults={
                'item_type': 'found',
                'category': categories['Electronics'],
                'location': locations['Central Library'],
                'location_detail': 'Table 14, 2nd floor silent study hall',
                'date_lost_or_found': today - timedelta(days=1),
                'description': 'Found a navy blue 15-inch Dell laptop left unattended near the window.',
                'status': 'REPORTED',
                'reported_by': alice,
            }
        )
        if created:
            PrivateDetail.objects.create(
                item=laptop_found,
                secret_question="What sticker is located beside the touchpad?",
                secret_answer="GitHub Octocat sticker with sunglasses",
                security_notes="Laptop has a small hairline scratch on the HDMI port side."
            )

        # Item 2: Found Wallet (by Alice) with a pending claim by Bob
        wallet_found, created = Item.objects.get_or_create(
            title="Black Leather Bi-fold Wallet",
            defaults={
                'item_type': 'found',
                'category': categories['IDs & Wallets'],
                'location': locations['Main Student Cafeteria'],
                'location_detail': 'Near the juice counter corner booth',
                'date_lost_or_found': today - timedelta(days=2),
                'description': 'Black leather wallet found under a bench. Contains various cards.',
                'status': 'CLAIM_PENDING',
                'reported_by': alice,
            }
        )
        if created:
            PrivateDetail.objects.create(
                item=wallet_found,
                secret_question="What specific credit/debit card bank and photo ID name is inside?",
                secret_answer="Chase Sapphire card and Student ID belonging to Bob",
                security_notes="Wallet holds exactly $32 cash and a metro pass."
            )
            # Create sample pending claim from Bob
            Claim.objects.create(
                item=wallet_found,
                claimant=bob,
                submitted_answer="Chase Sapphire card and my student ID under Bob",
                additional_proof="Also has my monthly metro transit pass in the left slot.",
                status='PENDING'
            )

        # Item 3: Lost Laptop Report (by Bob) - triggers matching engine!
        Item.objects.get_or_create(
            title="Blue Dell Laptop 15-inch",
            defaults={
                'item_type': 'lost',
                'category': categories['Electronics'],
                'location': locations['Central Library'],
                'location_detail': '2nd floor study area',
                'date_lost_or_found': today - timedelta(days=1),
                'description': 'Left my dark blue Dell laptop while rushing for afternoon lecture.',
                'status': 'REPORTED',
                'reported_by': bob,
            }
        )

        self.stdout.write(self.style.SUCCESS("Demo database successfully seeded!"))
        self.stdout.write(self.style.SUCCESS("Users created:"))
        self.stdout.write(" - Student: alice / password123")
        self.stdout.write(" - Student: bob / password123")
        self.stdout.write(" - Security Officer: officer_smith / password123")
        self.stdout.write(" - Admin: admin / admin123")
