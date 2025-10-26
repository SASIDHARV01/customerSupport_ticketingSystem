from django.urls import path
from .views import (
    register_view, 
    CustomLoginView, 
    admin_dashboard, 
    agent_dashboard, 
    customer_dashboard,
    logout_view,
    splash_view,
)

urlpatterns = [
    path('register/', register_view, name='register'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', logout_view, name='logout'),
    path('admin_dashboard/', admin_dashboard, name='admin_dashboard'),
    path('agent_dashboard/', agent_dashboard, name='agent_dashboard'),
    path('customer_dashboard/', customer_dashboard, name='customer_dashboard'),
    path('', splash_view, name='splash'), 
]