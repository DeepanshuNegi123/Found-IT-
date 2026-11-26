from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, default='tag', help_text="Emoji or icon label (e.g. 💻, 🎒, 🔑)")
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return f"{self.icon} {self.name}"


class CampusLocation(models.Model):
    name = models.CharField(max_length=100, unique=True, help_text="e.g. Central Library, Cafeteria")
    building_zone = models.CharField(max_length=100, blank=True, help_text="e.g. North Zone, Academic Block A")

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.building_zone})" if self.building_zone else self.name


class ItemQuerySet(models.QuerySet):
    def public_board(self):
        """
        Public board queryset:
        Only items in active report or pending claim states.
        Excludes internally resolved/disposed records.
        """
        return self.filter(status__in=['REPORTED', 'CLAIM_PENDING']).order_by('-created_at')

    def lost_items(self):
        return self.filter(item_type='lost')

    def found_items(self):
        return self.filter(item_type='found')


class PublicItemManager(models.Manager):
    def get_queryset(self):
        return ItemQuerySet(self.model, using=self._db)

    def public_board(self):
        return self.get_queryset().public_board()


class Item(models.Model):
    ITEM_TYPES = (
        ('lost', 'Lost Item (I lost something)'),
        ('found', 'Found Item (I found something)'),
    )

    STATUS_CHOICES = (
        ('REPORTED', 'Reported / Available'),
        ('CLAIM_PENDING', 'Claim Under Verification'),
        ('HANDOVER_READY', 'Verification Approved / Ready for Pickup'),
        ('RESOLVED', 'Returned to Owner'),
        ('DISPOSED', 'Disposed / Donated'),
    )

    item_type = models.CharField(max_length=10, choices=ITEM_TYPES, default='found')
    title = models.CharField(max_length=200, help_text="Short descriptive title, e.g., 'Blue Dell Laptop'")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='items')
    location = models.ForeignKey(CampusLocation, on_delete=models.PROTECT, related_name='items')
    location_detail = models.CharField(
        max_length=200,
        blank=True,
        help_text="Specific spot: e.g. Table 4, 2nd floor silent reading room"
    )
    date_lost_or_found = models.DateField(help_text="Date when item was lost or found")
    description = models.TextField(help_text="Public description. Do NOT include hidden serials or secret marks.")
    photo = models.FileField(upload_to='items/%Y/%m/', blank=True, null=True, help_text="Item photo")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='REPORTED')
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reported_items'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = PublicItemManager()

    class Meta:
        ordering = ['-created_at']

    def has_private_detail(self):
        return hasattr(self, 'private_detail')

    def __str__(self):
        return f"[{self.get_item_type_display().split()[0].upper()}] {self.title} - {self.location.name}"


class PrivateDetail(models.Model):
    """
    Stores privately held identifying traits that are NEVER displayed on the public board.
    Claimants must answer the verification challenge drawn from this model.
    Only Security Personnel and the original reporter can inspect the answer during claim verification.
    """
    item = models.OneToOneField(Item, on_delete=models.CASCADE, related_name='private_detail')
    secret_question = models.CharField(
        max_length=255,
        help_text="Challenge question for claimant (e.g., 'What wallpaper is set?', 'What is engraved on the back?')"
    )
    secret_answer = models.CharField(
        max_length=255,
        help_text="Correct answer/identifying trait known only to real owner"
    )
    security_notes = models.TextField(
        blank=True,
        help_text="Confidential notes for campus security custody desk"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Secret challenge for: {self.item.title}"
