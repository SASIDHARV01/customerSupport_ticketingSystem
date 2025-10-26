from django.contrib import admin
from .models import Ticket, Customer, Comment # Import Customer and Comment

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    # Add 'category' to the list_display
    list_display = ('id', 'title', 'customer', 'category', 'status', 'priority', 'agent_assigned', 'created_at')
    list_filter = ('status', 'priority', 'category', 'agent_assigned') # Add category and agent to filters
    search_fields = ('title', 'description', 'customer__user__username', 'tracking_id')
    
# Register your other models so you can see them in the admin
admin.site.register(Customer)
admin.site.register(Comment)
