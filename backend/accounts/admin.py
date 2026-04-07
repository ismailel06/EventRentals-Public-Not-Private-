from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html, mark_safe
from django.contrib import messages
from .models import User



@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    list_display = (
        'username', 'email', 'role_badge',
        'status_badge', 'id_card_thumb',
        'phone_number', 'is_staff', 'date_joined'
    )
    list_filter  = ('role', 'verification_status', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'phone_number')
    ordering = ('-date_joined',)
    list_per_page = 25
    actions = ['approve_users', 'reject_users']

    # Extend parent readonly_fields rather than replacing them
    readonly_fields = BaseUserAdmin.readonly_fields + (
        'date_joined', 'last_login', 'id_card_preview',
    )

    fieldsets = BaseUserAdmin.fieldsets + (
        ('📋 Platform Details', {
            'fields': ('role', 'verification_status', 'phone_number'),
        }),
        ('🪪 Identity Verification', {
            'fields': ('id_card', 'id_card_preview'),
            'description': 'Upload must be a clear photo of an official government ID.',
        }),
    )

    # ── List column: coloured role pill ──────────────────────────────────
    @admin.display(description='Role', ordering='role')
    def role_badge(self, obj):
        colors = {'OWNER': '#2563eb', 'USER': '#7c3aed'}
        color  = colors.get(obj.role, '#6b7280')
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;'
            'border-radius:20px;font-size:0.72rem;font-weight:700;">{}</span>',
            color, obj.get_role_display()
        )

    # ── List column: coloured verification pill ───────────────────────────
    @admin.display(description='Verification', ordering='verification_status')
    def status_badge(self, obj):
        configs = {
            'APPROVED': ('#10b981', '✔ Approved'),
            'PENDING':  ('#f59e0b', '⏳ Pending'),
            'REJECTED': ('#ef4444', '✖ Rejected'),
        }
        color, label = configs.get(obj.verification_status, ('#6b7280', '—'))
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;'
            'border-radius:20px;font-size:0.72rem;font-weight:700;">{}</span>',
            color, label
        )

    # ── List column: tiny thumbnail + "View" link ─────────────────────────
    @admin.display(description='ID Card')
    def id_card_thumb(self, obj):
        if obj.id_card:
            return format_html(
                '<a href="{}" target="_blank" title="Click to view full ID">'
                '<img src="{}" style="height:40px;width:60px;object-fit:cover;'
                'border-radius:5px;border:1px solid #d1d5db;vertical-align:middle;" />'
                '&nbsp;<span style="font-size:0.75rem;color:#2563eb;">View ↗</span>'
                '</a>',
                obj.id_card.url, obj.id_card.url
            )
        return mark_safe('<span style="color:#9ca3af;font-size:0.75rem;font-style:italic;">Not uploaded</span>')

    # ── Detail page: large preview image ─────────────────────────────────
    @admin.display(description='Preview')
    def id_card_preview(self, obj):
        if obj.id_card:
            return format_html(
                '<a href="{}" target="_blank">'
                '<img src="{}" style="max-width:380px;max-height:260px;'
                'border-radius:10px;border:2px solid #e5e7eb;'
                'box-shadow:0 4px 12px rgba(0,0,0,0.1);" />'
                '</a><br>'
                '<small style="color:#6b7280;">Click to open full image in a new tab.</small>',
                obj.id_card.url, obj.id_card.url
            )
        return mark_safe('<span style="color:#9ca3af;font-style:italic;">No ID card uploaded yet.</span>')

    # ── Bulk admin actions ────────────────────────────────────────────────
    @admin.action(description='✅ Approve selected users')
    def approve_users(self, request, queryset):
        updated = queryset.update(verification_status='APPROVED')
        self.message_user(
            request,
            f'{updated} user(s) approved successfully.',
            messages.SUCCESS
        )

    @admin.action(description='❌ Reject selected users')
    def reject_users(self, request, queryset):
        updated = queryset.update(verification_status='REJECTED')
        self.message_user(
            request,
            f'{updated} user(s) rejected.',
            messages.WARNING
        )
