from django.contrib import admin
from .models import ActionLog

class ActionLogAdmin(admin.ModelAdmin):
    list_display = ('action_type', 'user', 'timestamp')
    list_filter = ('action_type', 'timestamp')
    search_fields = ('details', 'user__username')
    readonly_fields = ('user', 'action_type', 'details', 'timestamp')

    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj=None):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

admin.site.register(ActionLog, ActionLogAdmin)
