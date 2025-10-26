from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm, CustomAuthenticationForm
from django.contrib.auth.views import LoginView
from customer.models import Customer
from django.urls import reverse_lazy


# --- NEW SPLASH PAGE VIEW ---
def splash_view(request):
    """
    Renders the splash page. If the user is already logged in,
    it redirects them to their correct dashboard.
    """
    if request.user.is_authenticated:
        if request.user.role == 'admin':
            return redirect('all_tickets_list') # Redirect admin to staff list
        elif request.user.role == 'agent':
            return redirect('all_tickets_list') # Redirect agent to staff list
        else:
            return redirect('customer_dashboard') # Redirect customer
    
    return render(request, 'authentication/splash.html')


# Registration view
def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()  
        
            if hasattr(user, 'role') and user.role == 'customer':
                Customer.objects.create(user=user)

            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'authentication/register.html', {'form': form})

# Login view
class CustomLoginView(LoginView):
    template_name = 'authentication/login.html'
    authentication_form = CustomAuthenticationForm

    def get_success_url(self):
        user = self.request.user
        # Redirect admin and agent to the functional support team list
        if user.role == 'admin' or user.role == 'agent':
            return reverse_lazy('all_tickets_list') 
        else:
            # Customers go to their dashboard
            return reverse_lazy('customer_dashboard')

# Logout view
def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect('login')

# --- OLD STATIC DASHBOARDS (safe to keep, but login won't point here) ---
@login_required
def admin_dashboard(request):
    return render(request, 'dashboard/admin_dashboard.html')

@login_required
def agent_dashboard(request):
    return render(request, 'dashboard/agent_dashboard.html')

@login_required
def customer_dashboard(request):
    return render(request, 'dashboard/customer_dashboard.html')

