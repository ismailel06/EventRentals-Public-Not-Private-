from django.contrib import admin
from django.utils.html import format_html
from .models import Thread, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ('sender', 'timestamp', 'is_read')
    fields = ('sender', 'body_text', 'is_read', 'timestamp')
    can_delete = False
    show_change_link = True


@admin.register(Thread)
class ThreadAdmin(admin.ModelAdmin):
    list_display = ('id', 'item_link', 'participants_list', 'message_count', 'updated_at')
    search_fields = ('item__title', 'participants__username')
    ordering = ('-updated_at',)
    readonly_fields = ('created_at', 'updated_at')
    inlines = [MessageInline]
    list_per_page = 20

    @admin.display(description='Item')
    def item_link(self, obj):
        if obj.item:
            return format_html('<a href="/admin/rentals/item/{}/change/">{}</a>', obj.item.pk, obj.item.title)
        return '—'

    @admin.display(description='Participants')
    def participants_list(self, obj):
        names = ', '.join(p.username for p in obj.participants.all()[:3])
        return names or '—'

    @admin.display(description='Messages')
    def message_count(self, obj):
        return format_html('<strong>{}</strong>', obj.messages.count())


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'sender', 'thread', 'body_preview', 'read_badge', 'timestamp')
    list_filter = ('is_read', 'timestamp')
    search_fields = ('sender__username', 'body_text')
    ordering = ('-timestamp',)
    readonly_fields = ('timestamp',)
    list_per_page = 30

    @admin.display(description='Preview')
    def body_preview(self, obj):
        return obj.body_text[:60] + ('…' if len(obj.body_text) > 60 else '')

    @admin.display(description='Read')
    def read_badge(self, obj):
        if obj.is_read:
            return format_html(
                '<span style="background:#10b981;color:#fff;padding:2px 8px;border-radius:20px;font-size:0.7rem;font-weight:700;">✔ Read</span>'
            )
        return format_html(
            '<span style="background:#f59e0b;color:#fff;padding:2px 8px;border-radius:20px;font-size:0.7rem;font-weight:700;">● Unread</span>'
        )
