# support_team/urls.py

from django.urls import path
from . import views

urlpatterns = [
    # --- Shared Views for Agents and Admins ---
    path('tickets/', views.all_tickets_list, name='all_tickets_list'),
    path('tickets/<int:ticket_id>/', views.ticket_detail_staff, name='ticket_detail_staff'),
    path('analytics/', views.analytics_dashboard, name='analytics_dashboard'),
    # --- Admin-Specific Actions ---
    path('tickets/assign/<int:ticket_id>/', views.assign_ticket, name='assign_ticket'),
    path('tickets/', views.all_tickets_list, name='all_tickets_list'),
    path('tickets/<int:ticket_id>/', views.ticket_detail_staff, name='ticket_detail_staff'),
    # --- Agent/Admin Actions ---
    path('tickets/update_status/<int:ticket_id>/', views.update_ticket_status, name='update_ticket_status'),
    path('tickets/add_comment/<int:ticket_id>/', views.add_ticket_comment, name='add_ticket_comment'),
]