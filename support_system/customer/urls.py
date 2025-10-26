from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='customer_dashboard'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('settings/', views.settings_view, name='settings'),
    path('ticket/create/', views.ticket_create, name='ticket_create'),
    path('ticket/<int:ticket_id>/', views.ticket_detail, name='ticket_detail'),
]