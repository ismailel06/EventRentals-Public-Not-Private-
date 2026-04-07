from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class ActionLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action_type = models.CharField(max_length=50) # e.g., 'CREATE_ITEM', 'APPROVE_USER'
    details = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action_type} at {self.timestamp}"
