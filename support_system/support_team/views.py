from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from customer.models import Ticket, Comment # Import the models we need
from authentication.models import User # Import the custom User model

# --- UPDATED IMPORTS ---
from django.db.models import Q, Count, Avg, F # Import Q, Count, Avg, F
from datetime import datetime, timedelta # Import datetime
import json # Import json
# -------------------------


# --- Permission Check Helpers ---
def is_agent_or_admin(user):
    return user.is_authenticated and (user.role == 'agent' or user.role == 'admin')

def is_admin(user):
    return user.is_authenticated and user.role == 'admin'


# ----------------------------------------
# NEW: ANALYTICS DASHBOARD (Admin Only)
# ----------------------------------------
@login_required
@user_passes_test(is_admin)
def analytics_dashboard(request):
    
    # 1. TICKET VOLUME (Last 30 days)
    # Get tickets from the last 30 days
    thirty_days_ago = datetime.now() - timedelta(days=30)
    tickets_last_30_days = Ticket.objects.filter(created_at__gte=thirty_days_ago)
    
    # Group by date
    daily_counts = tickets_last_30_days.extra(
        select={'day': "DATE(created_at)"}
    ).values('day').annotate(count=Count('id')).order_by('day')

    # Format for Chart.js
    daily_labels = [entry['day'].strftime('%Y-%m-%d') for entry in daily_counts]
    daily_data = [entry['count'] for entry in daily_counts]

    # 2. RESOLUTION TIME
    resolved_tickets = Ticket.objects.filter(status__in=['resolved', 'closed'])
    avg_resolution_time = resolved_tickets.aggregate(
        avg_time=Avg(F('updated_at') - F('created_at'))
    )['avg_time']
    
    avg_res_time_formatted = "N/A"
    if avg_resolution_time:
        # Format the timedelta to something readable (e.g., "1 day, 4:30:15")
        total_seconds = int(avg_resolution_time.total_seconds())
        days = total_seconds // 86400
        hours = (total_seconds % 86400) // 3600
        minutes = (total_seconds % 3600) // 60
        avg_res_time_formatted = f"{days}d, {hours}h, {minutes}m"


    # 3. AGENT PERFORMANCE (Tickets Closed)
    # --- 
    # --- THIS IS THE FINAL, CORRECTED, SIMPLER QUERY ---
    # ---
    # Start from the Ticket model, not the User model
    agent_performance = Ticket.objects.filter(
        status__in=['resolved', 'closed'],  # Get only resolved/closed tickets
        agent_assigned__isnull=False      # That actually have an agent
    ).values(
        'agent_assigned__username'        # Group them by the agent's username
    ).annotate(
        closed_tickets_count=Count('id')  # Count the tickets in each group
    ).order_by('-closed_tickets_count')     # Order by the count

    # Format for Chart.js
    # We also change the key to match the new query
    agent_labels = [agent['agent_assigned__username'] for agent in agent_performance]
    agent_data = [agent['closed_tickets_count'] for agent in agent_performance]

    # --- FIX: Create lookup maps from model CHOICES ---
    category_map = dict(Ticket.CATEGORY_CHOICES)
    priority_map = dict(Ticket.PRIORITY_CHOICES)

    # 4. TICKET STATS (By Category & Priority)
    category_distribution = Ticket.objects.values('category').annotate(count=Count('id')).order_by()
    priority_distribution = Ticket.objects.values('priority').annotate(count=Count('id')).order_by()

    # --- FIX: Use the maps to get display names ---
    category_labels = [category_map.get(item['category'], item['category']) for item in category_distribution]
    category_data = [item['count'] for item in category_distribution]

    priority_labels = [priority_map.get(item['priority'], item['priority']) for item in priority_distribution]
    priority_data = [item['count'] for item in priority_distribution]

    context = {
        'avg_res_time_formatted': avg_res_time_formatted,
        
        # Data for charts, safely passed as JSON strings
        'daily_labels': json.dumps(daily_labels),
        'daily_data': json.dumps(daily_data),
        'agent_labels': json.dumps(agent_labels),
        'agent_data': json.dumps(agent_data),
        'category_labels': json.dumps(category_labels),
        'category_data': json.dumps(category_data),
        'priority_labels': json.dumps(priority_labels),
        'priority_data': json.dumps(priority_data),
    }
    return render(request, 'support_team/analytics_dashboard.html', context)


# ----------------------------------------
# 1. TICKET LIST (Agent/Admin) - NOW WITH FILTERING
# ----------------------------------------
@login_required
@user_passes_test(is_agent_or_admin)
def all_tickets_list(request):
    
    # Get all filter parameters from the URL
    status_filter = request.GET.get('status')
    priority_filter = request.GET.get('priority')
    category_filter = request.GET.get('category')
    agent_filter = request.GET.get('agent_id') # Admin only
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    search_query = request.GET.get('search')

    # Start with a base queryset
    if request.user.role == 'agent':
        # Agents only see their own assigned tickets
        tickets = Ticket.objects.filter(agent_assigned=request.user)
        heading = f"My Assigned Tickets"
    else: 
        # Admins see all tickets
        tickets = Ticket.objects.all()
        heading = f"All Tickets"
        
        # Admin-specific filter
        if agent_filter and agent_filter != "All":
            tickets = tickets.filter(agent_assigned_id=agent_filter)

    # Apply common filters
    if status_filter and status_filter != "All":
        tickets = tickets.filter(status=status_filter)
    if priority_filter and priority_filter != "All":
        tickets = tickets.filter(priority=priority_filter)
    if category_filter and category_filter != "All":
        tickets = tickets.filter(category=category_filter)
    if from_date:
        tickets = tickets.filter(created_at__date__gte=from_date)
    if to_date:
        tickets = tickets.filter(created_at__date__lte=to_date)
    if search_query:
        tickets = tickets.filter(
            Q(title__icontains=search_query) | 
            Q(tracking_id__icontains=search_query) |
            Q(customer__user__username__icontains=search_query) # Search by customer name
        )

    # Order by most recently updated
    tickets = tickets.order_by('-updated_at')
        
    context = {
        'tickets': tickets,
        'heading': f"{heading} ({tickets.count()})",
        
        # Pass choices for the filter dropdowns
        'status_choices': Ticket.STATUS_CHOICES,
        'priority_choices': Ticket.PRIORITY_CHOICES,
        'category_choices': Ticket.CATEGORY_CHOICES,
        'agents': User.objects.filter(role='agent'), # For Admin filter
        
        # Pass current filter values back to the template
        'filters': {
            'status_filter': status_filter or '',
            'priority_filter': priority_filter or '',
            'category_filter': category_filter or '',
            'agent_filter': agent_filter or '',
            'from_date': from_date or '',
            'to_date': to_date or '',
            'search_query': search_query or '',
        }
    }
    return render(request, 'support_team/all_tickets_list.html', context)


# ----------------------------------------
# 2. STAFF TICKET DETAIL (Agent/Admin)
# ----------------------------------------
@login_required
@user_passes_test(is_agent_or_admin)
def ticket_detail_staff(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    
    # Security check: Agents can only view their own tickets (Admins can view all)
    if request.user.role == 'agent' and ticket.agent_assigned != request.user:
        messages.error(request, "You are not authorized to view this ticket.")
        return redirect('all_tickets_list')

    comments = ticket.comments.all().order_by('created_at') # Retrieve all comments
    agents = User.objects.filter(role='agent') # For assignment dropdown

    context = {
        'ticket': ticket,
        'comments': comments,
        'agents': agents,
        'status_choices': Ticket.STATUS_CHOICES,
    }
    return render(request, 'support_team/ticket_detail_staff.html', context)


# ----------------------------------------
# 3. TICKET ASSIGNMENT (Admin Only)
# ----------------------------------------
@login_required
@user_passes_test(is_admin)
def assign_ticket(request, ticket_id):
    if request.method == 'POST':
        ticket = get_object_or_404(Ticket, id=ticket_id)
        agent_id = request.POST.get('agent_id')
        
        if agent_id:
            agent = get_object_or_404(User, id=agent_id, role='agent')
            ticket.agent_assigned = agent
            if ticket.status == 'raised': # Only auto-update if it's a new ticket
                ticket.status = 'assigned' 
            ticket.save()
            
            # Add an internal note about the assignment
            Comment.objects.create(
                ticket=ticket,
                author=request.user,
                content=f"Ticket assigned to {agent.username} by {request.user.username}.",
                note_type='internal'
            )
            messages.success(request, f"Ticket {ticket.tracking_id} assigned to {agent.username}.")
        else:
            messages.error(request, "Please select an agent.")
            
    return redirect('ticket_detail_staff', ticket_id=ticket_id)


# ----------------------------------------
# 4. UPDATE STATUS (Agent/Admin)
# ----------------------------------------
@login_required
@user_passes_test(is_agent_or_admin)
def update_ticket_status(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    
    # Security check: Only assigned agent or admin can update
    if request.user.role == 'agent' and ticket.agent_assigned != request.user:
        messages.error(request, "You are not authorized to update this ticket's status.")
        return redirect('ticket_detail_staff', ticket_id=ticket_id)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status and new_status in [choice[0] for choice in Ticket.STATUS_CHOICES]:
            old_status = ticket.get_status_display()
            ticket.status = new_status
            ticket.save()
            
            # Add an internal note about the status change
            Comment.objects.create(
                ticket=ticket,
                author=request.user,
                content=f"Status changed from '{old_status}' to '{ticket.get_status_display()}' by {request.user.username}.",
                note_type='internal'
            )
            messages.success(request, f"Ticket status updated to {ticket.get_status_display()}.")
        else:
            messages.error(request, "Invalid status provided.")
            
    return redirect('ticket_detail_staff', ticket_id=ticket_id)


# ----------------------------------------
# 5. ADD COMMENT (Agent/Admin)
# ----------------------------------------
@login_required
@user_passes_test(is_agent_or_admin)
def add_ticket_comment(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    
    # Security check: Only assigned agent or admin can comment
    if request.user.role == 'agent' and ticket.agent_assigned != request.user:
        messages.error(request, "You are not authorized to comment on this ticket.")
        return redirect('ticket_detail_staff', ticket_id=ticket_id)

    if request.method == 'POST':
        content = request.POST.get('content')
        note_type = request.POST.get('note_type', 'public') # Default to public reply

        if content:
            Comment.objects.create(
                ticket=ticket,
                author=request.user,
                content=content,
                note_type=note_type
            )
            
            # If it's a public reply, change status to 'In Progress'
            if note_type == 'public' and ticket.status not in ['resolved', 'closed']:
                ticket.status = 'in_progress'
                ticket.save()
                
            messages.success(request, "Note/Reply added successfully.")
        else:
            messages.error(request, "Comment content cannot be empty.")
            
    return redirect('ticket_detail_staff', ticket_id=ticket_id)