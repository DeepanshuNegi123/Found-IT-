from django.contrib import admin
from .models import Category, CampusLocation, Item, PrivateDetail


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'description')
    search_fields = ('name',)


@admin.register(CampusLocation)
class CampusLocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'building_zone')
    search_fields = ('name', 'building_zone')


class PrivateDetailInline(admin.StackedInline):
    model = PrivateDetail
    extra = 0
    can_delete = False
    classes = ('collapse',)


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'item_type', 'category', 'location', 'status', 'reported_by', 'date_lost_or_found', 'created_at')
    list_filter = ('item_type', 'status', 'category', 'location', 'created_at')
    search_fields = ('title', 'description', 'location_detail')
    inlines = [PrivateDetailInline]
    date_hierarchy = 'created_at'

    actions = ['mark_as_resolved', 'mark_as_disposed']

    @admin.action(description="Mark selected items as Returned / Resolved")
    def mark_as_resolved(self, request, queryset):
        updated = queryset.update(status='RESOLVED')
        self.message_user(request, f"{updated} item(s) marked as Resolved.")

    @admin.action(description="Mark selected unclaimed items as Disposed")
    def mark_as_disposed(self, request, queryset):
        updated = queryset.update(status='DISPOSED')
        self.message_user(request, f"{updated} item(s) marked as Disposed.")


@admin.register(PrivateDetail)
class PrivateDetailAdmin(admin.ModelAdmin):
    list_display = ('item', 'secret_question', 'created_at')
    search_fields = ('item__title', 'secret_question', 'secret_answer')
