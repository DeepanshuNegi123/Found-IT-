import random
from django.db import models
from django.conf import settings
from items.models import Item


def generate_handover_otp():
    """Generates a secure 6-digit numeric OTP for physical handover verification."""
    return f"{random.randint(100000, 999999)}"


class Claim(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending Security Review'),
        ('APPROVED', 'Approved (OTP Issued for Pickup)'),
        ('REJECTED', 'Rejected (Mismatched Verification)'),
        ('COMPLETED', 'Completed & Handed Over'),
    )

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='claims')
    claimant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submitted_claims')
    submitted_answer = models.CharField(
        max_length=255,
        help_text="Your answer to the secret verification challenge question"
    )
    additional_proof = models.TextField(
        blank=True,
        help_text="Any additional distinguishing marks, serial numbers, or purchase invoice info"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    reviewer_notes = models.TextField(blank=True, help_text="Security officer assessment notes")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_claims'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Claim by {self.claimant.username} on '{self.item.title}' [{self.status}]"


class HandoverRecord(models.Model):
    """
    Supervised handover record linking the approved claim to physical campus custody.
    Requires in-person verification of a 6-digit OTP before item release.
    """
    claim = models.OneToOneField(Claim, on_delete=models.CASCADE, related_name='handover')
    otp_code = models.CharField(max_length=6, default=generate_handover_otp)
    custody_location = models.CharField(
        max_length=150,
        default='Central Security Desk - Lost & Found Locker',
        help_text="Physical custody holding location on campus"
    )
    is_verified = models.BooleanField(
        default=False,
        help_text="True once Security Officer verifies claimant's OTP in person"
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_handovers'
    )
    handed_over_at = models.DateTimeField(null=True, blank=True)
    handover_notes = models.TextField(blank=True, help_text="e.g. Student ID verified, signed physical register")
    feedback_rating = models.PositiveSmallIntegerField(null=True, blank=True, help_text="1-5 star rating from owner after handover")
    feedback_comment = models.TextField(blank=True, help_text="Optional owner experience feedback")
    feedback_submitted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Handover for Claim #{self.claim.id} (OTP Verified: {self.is_verified})"
