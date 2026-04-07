from django.urls import path
from . import views

urlpatterns = [
    path('inbox/', views.inbox_view, name='inbox'),
    path('thread/<int:pk>/', views.thread_view, name='thread_detail'),
    path('contact/<int:item_pk>/', views.start_conversation, name='start_conversation'),
]
