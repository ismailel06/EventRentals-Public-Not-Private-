from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='core_home'),
    path('browse/', views.browse_view, name='browse'),
    path('item/<int:pk>/', views.item_detail, name='item_detail'),
    path('item/create/', views.create_item, name='create_item'),
    path('item/<int:pk>/edit/', views.edit_item, name='edit_item'),
    path('item/<int:pk>/delete/', views.delete_item, name='delete_item'),
    path('dashboard/owner/', views.owner_dashboard, name='owner_dashboard'),
    path('dashboard/user/', views.user_dashboard, name='user_dashboard'),
    path('booking/<int:pk>/cancel/', views.cancel_booking, name='cancel_booking'),
    path('booking/<int:pk>/status/<str:status>/', views.update_booking_status, name='update_booking_status'),
    path('booking/<int:pk>/checkout/', views.checkout, name='checkout'),
    path('booking/<int:pk>/process_payment/', views.process_payment, name='process_payment'),
]
