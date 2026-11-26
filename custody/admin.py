from django.contrib import admin
from .models import Claim, HandoverRecord


class HandoverInline(admin.StackedInline):
    model = HandoverRecord
    extra = 0
    can_delete = False


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ('id', 'item', 'claimant', 'status', 'reviewed_by', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('item__title', 'claimant__username', 'submitted_answer')
    inlines = [HandoverInline]


@admin.register(HandoverRecord)
class HandoverRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'claim', 'otp_code', 'custody_location', 'is_verified', 'verified_by', 'handed_over_at')
    list_filter = ('is_verified', 'custody_location')
    search_fields = ('claim__item__title', 'otp_code', 'claim__claimant__username')
