from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Item, ItemImage, Booking, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('icon', 'name', 'item_count', 'description')
    search_fields = ('name',)

    @admin.display(description='Items')
    def item_count(self, obj):
        count = obj.items.filter(is_active=True).count()
        return format_html('<strong>{}</strong>', count)


class ItemImageInline(admin.TabularInline):
    model = ItemImage
    extra = 1
    readonly_fields = ('image_preview',)

    @admin.display(description='Preview')
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:60px;border-radius:6px;border:1px solid #e5e7eb;" />',
                obj.image.url
            )
        return '—'


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('thumbnail', 'title', 'owner', 'category', 'price_display', 'status_badge', 'created_at')
    list_filter = ('is_active', 'category', 'created_at')
    search_fields = ('title', 'description', 'owner__username')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')
    inlines = [ItemImageInline]
    list_per_page = 20
    date_hierarchy = 'created_at'

    @admin.display(description='')
    def thumbnail(self, obj):
        first = obj.images.first()
        if first:
            return format_html(
                '<img src="{}" style="height:44px;width:60px;object-fit:cover;border-radius:6px;border:1px solid #e5e7eb;" />',
                first.image.url
            )
        return format_html('<span style="color:#9ca3af;font-size:1.25rem;">📷</span>')

    @admin.display(description='Price / Day')
    def price_display(self, obj):
        return format_html('<strong>${}</strong>', obj.price_per_day)

    @admin.display(description='Status', boolean=False)
    def status_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="background:#10b981;color:#fff;padding:2px 10px;border-radius:20px;font-size:0.75rem;font-weight:700;">✔ Active</span>'
            )
        return format_html(
            '<span style="background:#ef4444;color:#fff;padding:2px 10px;border-radius:20px;font-size:0.75rem;font-weight:700;">✖ Inactive</span>'
        )


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'item_link', 'renter', 'start_date', 'end_date', 'total_price', 'status_badge', 'created_at')
    list_filter = ('status', 'created_at', 'start_date')
    search_fields = ('item__title', 'renter__username')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
    list_per_page = 25
    date_hierarchy = 'created_at'

    STATUS_COLORS = {
        'PENDING':   '#f59e0b',
        'ACCEPTED':  '#10b981',
        'REFUSED':   '#ef4444',
        'PAID':      '#3b82f6',
        'COMPLETED': '#6366f1',
        'CANCELLED': '#6b7280',
    }

    @admin.display(description='Item')
    def item_link(self, obj):
        return format_html('<a href="/admin/rentals/item/{}/change/">{}</a>', obj.item.pk, obj.item.title)

    @admin.display(description='Status')
    def status_badge(self, obj):
        color = self.STATUS_COLORS.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;border-radius:20px;font-size:0.75rem;font-weight:700;">{}</span>',
            color, obj.get_status_display()
        )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('booking', 'stars_display', 'comment_preview', 'created_at')
    list_filter = ('rating',)
    search_fields = ('comment', 'booking__item__title')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)

    @admin.display(description='Rating')
    def stars_display(self, obj):
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html('<span style="color:#f59e0b;font-size:1rem;">{}</span>', stars)

    @admin.display(description='Comment')
    def comment_preview(self, obj):
        return obj.comment[:60] + ('…' if len(obj.comment) > 60 else '')


@admin.register(ItemImage)
class ItemImageAdmin(admin.ModelAdmin):
    list_display = ('item', 'image_preview')
    search_fields = ('item__title',)

    @admin.display(description='Preview')
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:50px;border-radius:6px;border:1px solid #e5e7eb;" />',
                obj.image.url
            )
        return '—'
