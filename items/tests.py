from datetime import date
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from items.models import Category, CampusLocation, Item, PrivateDetail
from items.matcher import find_match_suggestions
from custody.models import Claim, HandoverRecord

User = get_user_model()


class SecurityRedactionTests(TestCase):
    """
    CRITICAL ACCEPTANCE CRITERIA TEST:
    Asserts exhaustively across all item states that private identifying fields
    (secret answers and security notes) NEVER appear in public board or public detail endpoints.
    """

    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Electronics', icon='💻')
        self.location = CampusLocation.objects.create(name='Library', building_zone='North')
        self.reporter = User.objects.create_user(username='reporter1', password='password123', role='student')

        self.secret_answers = []
        self.confidential_notes = []
        self.items_by_status = {}

        # Create items across various lifecycle states
        for status in ['REPORTED', 'CLAIM_PENDING', 'HANDOVER_READY', 'RESOLVED', 'DISPOSED']:
            secret_ans = f"CLASSIFIED_SECRET_ANSWER_{status}_123"
            conf_note = f"CONFIDENTIAL_OFFICER_NOTE_{status}_999"
            self.secret_answers.append(secret_ans)
            self.confidential_notes.append(conf_note)

            item = Item.objects.create(
                item_type='found',
                title=f"Item in state {status}",
                category=self.category,
                location=self.location,
                date_lost_or_found=date.today(),
                description=f"Public description for item {status}",
                status=status,
                reported_by=self.reporter
            )
            PrivateDetail.objects.create(
                item=item,
                secret_question=f"Challenge question for {status}?",
                secret_answer=secret_ans,
                security_notes=conf_note
            )
            self.items_by_status[status] = item

    def test_public_board_never_leaks_private_fields_for_any_item_state(self):
        """Asserts that the public board response contains NO secret answers or confidential notes."""
        response = self.client.get(reverse('board'))
        self.assertEqual(response.status_code, 200)

        response_content = response.content.decode('utf-8')

        for secret_ans in self.secret_answers:
            self.assertNotIn(
                secret_ans,
                response_content,
                f"SECURITY VIOLATION: Secret answer '{secret_ans}' leaked on public board!"
            )

        for conf_note in self.confidential_notes:
            self.assertNotIn(
                conf_note,
                response_content,
                f"SECURITY VIOLATION: Confidential notes '{conf_note}' leaked on public board!"
            )

    def test_public_item_detail_never_leaks_secret_answer_or_notes(self):
        """Asserts that public detail views only show challenge questions, never secret answers or notes."""
        for status, item in self.items_by_status.items():
            response = self.client.get(reverse('item_detail', args=[item.id]))
            self.assertEqual(response.status_code, 200)

            content = response.content.decode('utf-8')
            secret_ans = item.private_detail.secret_answer
            conf_note = item.private_detail.security_notes

            # Must NEVER contain the secret answer or confidential notes
            self.assertNotIn(
                secret_ans,
                content,
                f"SECURITY VIOLATION: Secret answer leaked on detail page for state '{status}'!"
            )
            self.assertNotIn(
                conf_note,
                content,
                f"SECURITY VIOLATION: Confidential notes leaked on detail page for state '{status}'!"
            )


class MatchingEngineTests(TestCase):
    """Verifies the multi-attribute proximity matching algorithm."""

    def setUp(self):
        self.category = Category.objects.create(name='Electronics', icon='💻')
        self.location = CampusLocation.objects.create(name='Central Library', building_zone='North')
        self.user = User.objects.create_user(username='tester1', password='password123')

        # Found item
        self.found_item = Item.objects.create(
            item_type='found',
            title='Blue Dell Laptop',
            category=self.category,
            location=self.location,
            date_lost_or_found=date.today(),
            description='Blue Dell laptop found in quiet study room',
            status='REPORTED',
            reported_by=self.user
        )

        # Lost item
        self.lost_item = Item.objects.create(
            item_type='lost',
            title='Dell Laptop Blue 15inch',
            category=self.category,
            location=self.location,
            date_lost_or_found=date.today(),
            description='Lost my blue Dell laptop during study session',
            status='REPORTED',
            reported_by=self.user
        )

    def test_matching_engine_calculates_high_confidence_match(self):
        matches = find_match_suggestions(self.found_item)
        self.assertTrue(len(matches) >= 1)

        best_match = matches[0]
        self.assertEqual(best_match['item'].id, self.lost_item.id)
        self.assertGreaterEqual(best_match['score'], 70)
        self.assertEqual(best_match['confidence'], 'High')


class CustodyAndHandoverWorkflowTests(TestCase):
    """Verifies ownership challenge submission, security review, and OTP-supervised handover."""

    def setUp(self):
        self.category = Category.objects.create(name='Wallets', icon='💳')
        self.location = CampusLocation.objects.create(name='Cafeteria')
        self.reporter = User.objects.create_user(username='finder', password='password123', role='student')
        self.claimant = User.objects.create_user(username='owner', password='password123', role='student')
        self.officer = User.objects.create_user(username='officer', password='password123', role='security', is_staff=True)

        self.item = Item.objects.create(
            item_type='found',
            title='Brown Leather Wallet',
            category=self.category,
            location=self.location,
            date_lost_or_found=date.today(),
            description='Leather wallet found on table',
            status='REPORTED',
            reported_by=self.reporter
        )
        self.private_detail = PrivateDetail.objects.create(
            item=self.item,
            secret_question='What is the ID number inside?',
            secret_answer='STUDENT-9922',
            security_notes='Has $20 bill'
        )

    def test_full_claim_and_handover_workflow(self):
        client = Client()

        # 1. Claimant submits challenge answer
        client.login(username='owner', password='password123')
        claim_response = client.post(reverse('submit_claim', args=[self.item.id]), {
            'submitted_answer': 'STUDENT-9922',
            'additional_proof': 'Has a green bus pass'
        })
        self.assertEqual(claim_response.status_code, 302)

        claim = Claim.objects.get(item=self.item, claimant=self.claimant)
        self.assertEqual(claim.status, 'PENDING')
        self.item.refresh_from_db()
        self.assertEqual(self.item.status, 'CLAIM_PENDING')

        # 2. Security officer reviews and approves claim
        client.login(username='officer', password='password123')
        review_response = client.post(reverse('review_claim', args=[claim.id]), {
            'action': 'approve',
            'reviewer_notes': 'Answer matches student ID record'
        })
        self.assertEqual(review_response.status_code, 302)

        claim.refresh_from_db()
        self.assertEqual(claim.status, 'APPROVED')
        self.assertTrue(hasattr(claim, 'handover'))
        self.assertEqual(len(claim.handover.otp_code), 6)

        # 3. Supervised In-Person Handover with OTP
        handover = claim.handover
        # Try invalid OTP first
        invalid_otp_response = client.post(reverse('verify_handover_otp', args=[handover.id]), {
            'otp_code': '000000',
            'custody_location': 'Security Desk A'
        })
        handover.refresh_from_db()
        self.assertFalse(handover.is_verified)

        # Enter valid OTP
        valid_otp_response = client.post(reverse('verify_handover_otp', args=[handover.id]), {
            'otp_code': handover.otp_code,
            'custody_location': 'Security Desk A',
            'handover_notes': 'Claimant student ID verified'
        })
        self.assertEqual(valid_otp_response.status_code, 302)

        handover.refresh_from_db()
        claim.refresh_from_db()
        self.item.refresh_from_db()

        self.assertTrue(handover.is_verified)
        self.assertEqual(claim.status, 'COMPLETED')
        self.assertEqual(self.item.status, 'RESOLVED')


class ItemReportingTests(TestCase):
    """Verifies that submitting the report form creates Item and PrivateDetail records in the DB."""

    def setUp(self):
        self.category = Category.objects.create(name='Bags', icon='🎒')
        self.location = CampusLocation.objects.create(name='Gym')
        self.user = User.objects.create_user(username='reporter_test', password='password123')

    def test_report_found_item_persists_to_database(self):
        client = Client()
        client.login(username='reporter_test', password='password123')
        initial_items = Item.objects.count()
        initial_privates = PrivateDetail.objects.count()

        response = client.post(reverse('report_item'), {
            'item_type': 'found',
            'title': 'Red Gym Backpack',
            'category': self.category.id,
            'location': self.location.id,
            'location_detail': 'Bench near locker 12',
            'date_lost_or_found': '2026-10-12',
            'description': 'Red backpack found on bench.',
            'secret_question': 'What keychain is attached?',
            'secret_answer': 'Iron Man figurine',
            'security_notes': 'Contains gym clothes'
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Item.objects.count(), initial_items + 1)
        self.assertEqual(PrivateDetail.objects.count(), initial_privates + 1)

        item = Item.objects.get(title='Red Gym Backpack')
        self.assertEqual(item.reported_by, self.user)
        self.assertEqual(item.status, 'REPORTED')
        self.assertTrue(hasattr(item, 'private_detail'))
        self.assertEqual(item.private_detail.secret_answer, 'Iron Man figurine')

    def test_report_lost_item_persists_to_database(self):
        client = Client()
        client.login(username='reporter_test', password='password123')
        initial_items = Item.objects.count()

        response = client.post(reverse('report_item'), {
            'item_type': 'lost',
            'title': 'Lost Sony Headphones',
            'category': self.category.id,
            'location': self.location.id,
            'location_detail': 'Weight room',
            'date_lost_or_found': '2026-10-12',
            'description': 'Black over-ear headphones.'
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Item.objects.count(), initial_items + 1)

        item = Item.objects.get(title='Lost Sony Headphones')
        self.assertEqual(item.item_type, 'lost')
        self.assertEqual(item.status, 'REPORTED')

