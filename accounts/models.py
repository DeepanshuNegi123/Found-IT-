from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    """
    Custom user model for FoundIt campus platform.
    Defines distinct roles:
    - student: can report items, search public board, claim found items.
    - security: manages item custody, evaluates ownership challenges, supervises handovers with OTP.
    - admin: campus administrator managing categories, locations, and audit reports.
    """
    ROLE_CHOICES = (
        ('student', 'Student / Campus Member'),
        ('security', 'Security Personnel'),
        ('admin', 'Campus Administrator'),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='student',
        help_text="Role determining permissions across the platform"
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        help_text="Campus contact number for claim & handover alerts"
    )
    campus_id = models.CharField(
        max_length=50,
        blank=True,
        help_text="Student ID or Staff Badge Number"
    )

    @property
    def is_security_officer(self):
        return self.role == 'security' or self.is_superuser

    @property
    def is_campus_admin(self):
        return self.role == 'admin' or self.is_superuser

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
