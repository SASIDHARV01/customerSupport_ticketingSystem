from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
# Import the Comment model (this was missing before)
from .models import Customer, Ticket, Comment 


# -------------------------------
# CUSTOMER DASHBOARD
# -------------------------------
@login_required
def dashboard(request):
    customer = get_object_or_404(Customer, user=request.user)

    # Base queryset
    tickets = Ticket.objects.filter(customer=customer)

    # Filters
    status_filter = request.GET.get('status')
    priority_filter = request.GET.get('priority')
    category_filter = request.GET.get('category') # Added category filter
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    search_query = request.GET.get('search')

    if status_filter:
        tickets = tickets.filter(status=status_filter)
    if priority_filter:
        tickets = tickets.filter(priority=priority_filter)
    if category_filter:
        tickets = tickets.filter(category=category_filter) # Added category filter logic
    if from_date:
        tickets = tickets.filter(created_at__date__gte=from_date)
    if to_date:
        tickets = tickets.filter(created_at__date__lte=to_date)
    if search_query:
        tickets = tickets.filter(
            Q(title__icontains=search_query) | 
            Q(tracking_id__icontains=search_query) # Changed from id to tracking_id
        )

    # Order by most recent
    tickets = tickets.order_by('-updated_at')
    
    # ****** NEW LOGIC TO FIX THE ERROR ******
    # Define the order of statuses for the timeline
    status_list = ['raised', 'assigned', 'in_progress', 'on_hold', 'resolved', 'closed']
    
    # Calculate the status index for each ticket
    for ticket in tickets:
        try:
            # Find the position of the ticket's status in our list
            ticket.status_index = status_list.index(ticket.status)
        except ValueError:
            # If status is not in the list (e.g., 'on_hold' and ticket is not on hold), set a base index
            if ticket.status in ['resolved', 'closed']:
                ticket.status_index = 4 # Default to resolved step
            else:
                 ticket.status_index = 0 # Default to first step
    # *****************************************

    # Ticket summary counts
    all_tickets = Ticket.objects.filter(customer=customer)
    summary = {
        'total': all_tickets.count(),
        'in_progress': all_tickets.filter(status='in_progress').count(),
        # "Needs Attention" = raised or assigned
        'needs_attention': all_tickets.filter(status__in=['raised', 'assigned']).count(), 
        'closed': all_tickets.filter(status__in=['resolved', 'closed']).count(),
    }

    context = {
        'tickets': tickets,
        'summary': summary,
        
        # Pass choices for the filter dropdowns
        'status_choices': Ticket.STATUS_CHOICES,
        'priority_choices': Ticket.PRIORITY_CHOICES,
        'category_choices': Ticket.CATEGORY_CHOICES,
        
        # Pass current filter values back to the template
        'status_filter': status_filter or '',
        'priority_filter': priority_filter or '',
        'category_filter': category_filter or '',
        'from_date': from_date or '',
        'to_date': to_date or '',
        'search_query': search_query or '',
    }
    return render(request, 'customer/dashboard.html', context)


# -------------------------------
# PROFILE EDIT PAGE
# -------------------------------
@login_required
def profile_edit(request):
    customer = get_object_or_404(Customer, user=request.user)
    if request.method == 'POST':
        # Simple update logic (can be replaced with a form later)
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        
        customer.phone = request.POST.get('phone', '')
        customer.organization = request.POST.get('organization', '')
        customer.save()
        
        messages.success(request, 'Profile updated successfully.')
        return redirect('profile_edit')

    return render(request, 'customer/profile_edit.html', {'customer': customer})


# -------------------------------
# SETTINGS PAGE
# -------------------------------
@login_required
def settings_view(request):
    # Placeholder for theme or notification settings
    context = {'theme': 'Light', 'notifications': True}
    return render(request, 'customer/settings.html', context)


# -------------------------------
# TICKET CREATE PAGE
# -------------------------------
@login_required
def ticket_create(request):
    customer = get_object_or_404(Customer, user=request.user)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        priority = request.POST.get('priority', 'medium')
        category = request.POST.get('category', 'general') # Get category
        description = request.POST.get('description', '')
        attachment = request.FILES.get('attachment') # Get file

        if title and description: # Ensure title and description are present
            Ticket.objects.create(
                customer=customer,
                title=title,
                description=description,
                priority=priority,
                category=category, # Save category
                attachment=attachment # Save attachment
            )
            messages.success(request, 'Ticket created successfully!')
            return redirect('customer_dashboard')
        else:
            messages.error(request, 'Please fill out all required fields.')

    context = {
        'priority_choices': Ticket.PRIORITY_CHOICES,
        'category_choices': Ticket.CATEGORY_CHOICES,
    }
    return render(request, 'customer/ticket_create.html', context)


# -------------------------------
# TICKET DETAIL PAGE
# -------------------------------
@login_required
def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id, customer__user=request.user)
    comments = ticket.comments.filter(note_type='public').order_by('created_at') # Only public comments

    # ****** NEW LOGIC TO FIX THE ERROR (Same as dashboard) ******
    status_list = ['raised', 'assigned', 'in_progress', 'on_hold', 'resolved', 'closed']
    try:
        ticket.status_index = status_list.index(ticket.status)
    except ValueError:
        if ticket.status in ['resolved', 'closed']:
            ticket.status_index = 4
        else:
            ticket.status_index = 0
    # **********************************************************

    context = {
        'ticket': ticket,
        'comments': comments,
    }
    return render(request, 'customer/ticket_detail.html', context)

# -------------------------------
# CUSTOMER ACTIONS (NEW VIEWS)
# -------------------------------
@login_required
def add_customer_comment(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id, customer__user=request.user)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Comment.objects.create(
                ticket=ticket,
                author=request.user,
                content=content,
                note_type='public' # Customer comments are always public
            )
            # Re-open the ticket if customer comments on a resolved ticket
            if ticket.status == 'resolved':
                ticket.status = 'in_progress'
                ticket.save()
            messages.success(request, 'Your reply has been added.')
        else:
            messages.error(request, 'Reply content cannot be empty.')
    return redirect('ticket_detail', ticket_id=ticket.id)


@login_required
def close_customer_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id, customer__user=request.user)
    if request.method == 'POST':
        # Only allow closing if it's resolved
        if ticket.status == 'resolved':
            ticket.status = 'closed'
            ticket.save()
            messages.success(request, 'Ticket has been marked as closed.')
        else:
            messages.error(request, 'Only resolved tickets can be closed.')
    return redirect('ticket_detail', ticket_id=ticket.id)