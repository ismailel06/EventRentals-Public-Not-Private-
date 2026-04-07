from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from .models import Item, Booking, ItemImage, Category
from .forms import ItemForm, BookingForm


def home_view(request):
    """Landing page: hero, featured categories, how it works."""
    categories = Category.objects.annotate(item_count=Count('items', filter=Q(items__is_active=True)))
    featured_items = Item.objects.filter(is_active=True).select_related('category', 'owner').prefetch_related('images')[:6]
    total_items = Item.objects.filter(is_active=True).count()
    total_owners = Item.objects.filter(is_active=True).values('owner').distinct().count()
    total_categories = Category.objects.count()

    context = {
        'categories': categories,
        'featured_items': featured_items,
        'total_items': total_items,
        'total_owners': total_owners,
        'total_categories': total_categories,
    }
    return render(request, 'rentals/home.html', context)


def browse_view(request):
    """Category browsing page with search and category filtering."""
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')

    items = Item.objects.filter(is_active=True).select_related('category', 'owner').prefetch_related('images')

    if query:
        items = items.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )

    selected_category = None
    if category_id:
        try:
            selected_category = Category.objects.get(pk=category_id)
            items = items.filter(category=selected_category)
        except Category.DoesNotExist:
            pass

    categories = Category.objects.annotate(item_count=Count('items', filter=Q(items__is_active=True)))
    total_results = items.count()

    context = {
        'items': items,
        'categories': categories,
        'query': query,
        'selected_category': selected_category,
        'total_results': total_results,
    }
    return render(request, 'rentals/browse.html', context)


def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to book this item.")
            return redirect('login')
        
        # Enforcement: User must be approved to book
        if request.user.verification_status != 'APPROVED':
            messages.error(request, "Your account must be verified before you can book items. Please check your profile.")
            return redirect('profile')

        if request.user == item.owner:
            messages.error(request, "You cannot book your own item.")
            return redirect('item_detail', pk=pk)
            
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.renter = request.user
            booking.item = item
            days = (booking.end_date - booking.start_date).days
            if days <= 0:
                messages.error(request, "End date must be after start date.")
            else:
                booking.total_price = days * item.price_per_day
                booking.save()
                messages.success(request, "Booking requested successfully!")
                return redirect('user_dashboard')
    else:
        form = BookingForm()
    
    return render(request, 'rentals/item_detail.html', {'item': item, 'form': form})


@login_required
def create_item(request):
    # Enforcement: Only verified owners can create listings
    if request.user.role != 'OWNER':
        messages.error(request, "Only owners can create listings.")
        return redirect('core_home')
    
    if request.user.verification_status != 'APPROVED':
        messages.error(request, "Your account must be verified before you can list items. Please visit your profile.")
        return redirect('profile')
        
    if request.method == 'POST':
        form = ItemForm(request.POST)
        images = request.FILES.getlist('images')
        if form.is_valid():
            item = form.save(commit=False)
            item.owner = request.user
            item.save()
            for img in images:
                ItemImage.objects.create(item=item, image=img)
            messages.success(request, "Item listed successfully!")
            return redirect('owner_dashboard')
    else:
        form = ItemForm()
    return render(request, 'rentals/item_form.html', {'form': form, 'is_edit': False})


@login_required
def edit_item(request, pk):
    """Owner can edit their listing."""
    item = get_object_or_404(Item, pk=pk, owner=request.user)

    if request.method == 'POST':
        form = ItemForm(request.POST, instance=item)
        images = request.FILES.getlist('images')
        if form.is_valid():
            form.save()
            for img in images:
                ItemImage.objects.create(item=item, image=img)
            messages.success(request, "Listing updated successfully!")
            return redirect('owner_dashboard')
    else:
        form = ItemForm(instance=item)

    return render(request, 'rentals/item_form.html', {
        'form': form,
        'is_edit': True,
        'item': item,
    })


@login_required
def delete_item(request, pk):
    """Owner can delete their listing."""
    item = get_object_or_404(Item, pk=pk, owner=request.user)

    if request.method == 'POST':
        title = item.title
        item.delete()
        messages.success(request, f'"{title}" has been deleted.')
        return redirect('owner_dashboard')

    return render(request, 'rentals/item_confirm_delete.html', {'item': item})


@login_required
def owner_dashboard(request):
    if request.user.role != 'OWNER':
        return redirect('core_home')
    items = Item.objects.filter(owner=request.user).prefetch_related('images')
    bookings = Booking.objects.filter(item__owner=request.user).order_by('-created_at').select_related('item', 'renter')
    
    # Mark pending bookings as seen by owner
    bookings.filter(status='PENDING', is_seen_by_owner=False).update(is_seen_by_owner=True)
    return render(request, 'rentals/owner_dashboard.html', {'items': items, 'bookings': bookings})


@login_required
def user_dashboard(request):
    bookings = Booking.objects.filter(renter=request.user).order_by('-created_at').select_related('item', 'item__owner')
    return render(request, 'rentals/user_dashboard.html', {'bookings': bookings})


@login_required
def cancel_booking(request, pk):
    """Renter can cancel their pending booking."""
    booking = get_object_or_404(Booking, pk=pk, renter=request.user)

    if booking.status not in ('PENDING', 'ACCEPTED'):
        messages.error(request, "This booking cannot be cancelled.")
        return redirect('user_dashboard')

    if request.method == 'POST':
        booking.status = 'CANCELLED'
        booking.save()
        messages.success(request, f'Booking for "{booking.item.title}" has been cancelled.')
        return redirect('user_dashboard')

    return render(request, 'rentals/booking_confirm_cancel.html', {'booking': booking})


@login_required
def update_booking_status(request, pk, status):
    booking = get_object_or_404(Booking, pk=pk, item__owner=request.user)
    if status in dict(Booking.STATUS_CHOICES):
        booking.status = status
        booking.save()
        messages.success(request, f"Booking status updated to {status}.")
    return redirect('owner_dashboard')

@login_required
def checkout(request, pk):
    """Checkout page for a renter to pay for an accepted booking."""
    booking = get_object_or_404(Booking, pk=pk, renter=request.user)
    
    if booking.status != 'ACCEPTED':
        messages.error(request, 'This booking is not available for payment.')
        return redirect('user_dashboard')
        
    return render(request, 'rentals/checkout.html', {'booking': booking})


@login_required
def process_payment(request, pk):
    """Process simulated payment and mark booking as paid."""
    booking = get_object_or_404(Booking, pk=pk, renter=request.user)
    
    if request.method == 'POST':
        if booking.status == 'ACCEPTED':
            booking.status = 'PAID'
            booking.save()
            messages.success(request, 'Payment successful! Your booking is confirmed.')
        else:
            messages.error(request, 'Payment failed. Booking is not in accepted state.')
            
    return redirect('user_dashboard')
