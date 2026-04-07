from messaging.models import Message
from rentals.models import Booking

def notification_counts(request):
    if request.user.is_authenticated:
        # Count unread messages for the user (where they are participants but NOT the sender)
        # Actually any message in their threads that is_read=False and sender != request.user
        unread_messages = Message.objects.filter(
            thread__participants=request.user,
            is_read=False
        ).exclude(sender=request.user).count()

        # Count unseen booking requests for owners
        new_requests = 0
        if request.user.role == 'OWNER':
            new_requests = Booking.objects.filter(
                item__owner=request.user,
                status='PENDING',
                is_seen_by_owner=False
            ).count()

        return {
            'unread_messages_count': unread_messages,
            'new_requests_count': new_requests,
            'total_notifications_count': unread_messages + new_requests,
        }
    return {
        'unread_messages_count': 0,
        'new_requests_count': 0,
        'total_notifications_count': 0,
    }
