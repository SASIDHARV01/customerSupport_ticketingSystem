from django.db import models
from django.conf import settings
import uuid 
from authentication.models import User 

class Customer(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="customer_profile")
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=10, blank=True, null=True)
    organization = models.CharField(max_length=200, blank=True, null=True)
    profile_image = models.ImageField(upload_to='customer_profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - Customer Profile"


class Ticket(models.Model):
    # Updated Status Choices for better flow management
    STATUS_CHOICES = [
        ('raised', 'Ticket Raised'),
        ('assigned', 'Agent Assigned'), # New Status
        ('in_progress', 'In Progress'),
        ('on_hold', 'On Hold'),         # New Status
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),           # New Status
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'), # Added critical
    ]
    
    # ****** NEW FIELD HERE ******
    CATEGORY_CHOICES = [
        ('technical', 'Technical Support'),
        ('billing', 'Billing & Payments'),
        ('general', 'General Inquiry'),
        ('bug_report', 'Bug Report'),
    ]
    # *****************************

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='tickets')
    
    agent_assigned = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        limit_choices_to={'role': 'agent'}, 
        related_name='assigned_tickets',
        null=True, 
        blank=True
    )
    
    tracking_id = models.CharField(max_length=12, unique=True, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()
    
    # ****** NEW FIELD ADDED TO THE MODEL ******
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    # *****************************************
    
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='raised')
    
    is_closed = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    attachment = models.FileField(upload_to='ticket_attachments/', blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.tracking_id:
            self.tracking_id = str(uuid.uuid4()).split('-')[0].upper()
        
        self.is_closed = self.status in ['resolved', 'closed']
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.tracking_id})"


class Comment(models.Model):
    TICKET_NOTE_CHOICES = [
        ('public', 'Public Reply (Visible to Customer)'),
        ('internal', 'Internal Note (Only visible to Agents/Admins)'),
    ]
    
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    note_type = models.CharField(max_length=10, choices=TICKET_NOTE_CHOICES, default='public')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment on {self.ticket.tracking_id} by {self.author.username}"
