from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages as django_messages
from django.db.models import Q, Max, Count
from .models import Thread, Message
from rentals.models import Item


@login_required
def inbox_view(request):
    """List all conversation threads for the logged-in user."""
    threads = (
        Thread.objects
        .filter(participants=request.user)
        .annotate(
            last_message_time=Max('messages__timestamp'),
            message_count=Count('messages'),
        )
        .order_by('-last_message_time')
        .prefetch_related('participants', 'messages')
        .select_related('item')
    )

    # Attach helper data for each thread
    thread_list = []
    for thread in threads:
        last_msg = thread.messages.order_by('-timestamp').first()
        other_user = thread.participants.exclude(pk=request.user.pk).first()
        has_unread = thread.messages.exclude(sender=request.user).filter(is_read=False).exists()
        thread_list.append({
            'thread': thread,
            'has_unread': has_unread,
            'other_user': other_user,
            'last_message': last_msg,
        })

    return render(request, 'messaging/inbox.html', {'thread_list': thread_list})


@login_required
def thread_view(request, pk):
    """View a single conversation thread and send messages."""
    thread = get_object_or_404(Thread, pk=pk)

    # Security: only participants can view
    if not thread.participants.filter(pk=request.user.pk).exists():
        django_messages.error(request, "You don't have access to this conversation.")
        return redirect('inbox')

    if request.method == 'POST':
        body = request.POST.get('body', '').strip()
        if body:
            Message.objects.create(
                thread=thread,
                sender=request.user,
                body_text=body,
            )
            return redirect('thread_detail', pk=thread.pk)

    msgs = thread.messages.order_by('timestamp').select_related('sender')
    other_user = thread.participants.exclude(pk=request.user.pk).first()

    # Mark incoming messages as read
    thread.messages.exclude(sender=request.user).filter(is_read=False).update(is_read=True)

    return render(request, 'messaging/thread.html', {
        'thread': thread,
        'messages_list': msgs,
        'other_user': other_user,
    })


@login_required
def start_conversation(request, item_pk):
    """Start or resume a conversation about a specific item with its owner."""
    item = get_object_or_404(Item, pk=item_pk)

    if request.user == item.owner:
        django_messages.error(request, "You cannot message yourself about your own item.")
        return redirect('item_detail', pk=item_pk)

    # Check if a thread already exists between these two users for this item
    existing_thread = (
        Thread.objects
        .filter(item=item)
        .filter(participants=request.user)
        .filter(participants=item.owner)
        .first()
    )

    if existing_thread:
        return redirect('thread_detail', pk=existing_thread.pk)

    # Create new thread
    thread = Thread.objects.create(item=item)
    thread.participants.add(request.user, item.owner)

    # Send initial message if provided
    body = request.POST.get('body', '').strip()
    if body:
        Message.objects.create(
            thread=thread,
            sender=request.user,
            body_text=body,
        )

    return redirect('thread_detail', pk=thread.pk)
