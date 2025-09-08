from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.http import HttpResponseRedirect
from django.contrib.auth.models import User
from tools.models import Tool, UserProfile
from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserProfileForm, UserUpdateForm
import logging

logger = logging.getLogger(__name__)


class CustomLoginView(LoginView):
    form_class = CustomAuthenticationForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True
    
    def dispatch(self, request, *args, **kwargs):
        """Handle admin user redirection and session management"""
        # If user is already authenticated and is staff trying to access regular login
        if request.user.is_authenticated:
            if request.user.is_staff:
                messages.info(request, f'You are logged in as admin user {request.user.username}. Access admin panel or logout first to login as regular user.')
                return HttpResponseRedirect('/')
            else:
                return HttpResponseRedirect(self.get_success_url())
        
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        """Add success message and handle user session for regular users"""
        user = form.get_user()
        
        # Log the user in
        login(self.request, user)
        
        # Set session data to distinguish regular user login
        self.request.session['user_type'] = 'regular'
        self.request.session['login_method'] = 'user_portal'
        
        name = user.first_name if user.first_name else user.username
        
        if user.is_staff:
            messages.success(self.request, f'Welcome back, {name}! You have admin privileges. You can access the admin panel if needed.')
        else:
            messages.success(self.request, f'Welcome back, {name}! You have successfully logged in.')
        
        logger.info(f'Regular user login: {user.username} from {self.request.META.get("REMOTE_ADDR")}')
        
        return HttpResponseRedirect(self.get_success_url())
    
    def get_success_url(self):
        return reverse_lazy('tools:home')


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('tools:home')
    
    def dispatch(self, request, *args, **kwargs):
        """Add success message when user logs out and handle session cleanup"""
        if request.user.is_authenticated:
            name = request.user.first_name if request.user.first_name else request.user.username
            user_type = request.session.get('user_type', 'unknown')
            login_method = request.session.get('login_method', 'unknown')
            
            logger.info(f'User logout: {request.user.username} (type: {user_type}, method: {login_method})')
            
            if user_type == 'regular':
                messages.success(request, f'Goodbye, {name}! You have successfully logged out from the user portal.')
            else:
                messages.success(request, f'Goodbye, {name}! You have successfully logged out.')
            
            # Clear session data
            request.session.flush()
            
        return super().dispatch(request, *args, **kwargs)


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('tools:home')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Log the user in
        login(self.request, self.object)
        
        # Set session data for new user
        self.request.session['user_type'] = 'regular'
        self.request.session['login_method'] = 'registration'
        self.request.session['newly_registered'] = True
        
        name = self.object.first_name if self.object.first_name else self.object.username
        messages.success(self.request, f'Welcome to AI Tools Directory, {name}! Your account has been created successfully and you are now logged in.')
        
        logger.info(f'New user registration: {self.object.username} from {self.request.META.get("REMOTE_ADDR")}')
        
        return response


@login_required
def profile(request):
    """Unified profile page with view and edit functionality"""
    user = request.user
    try:
        profile = user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=user)
        logger.info(f'Created new UserProfile for user: {user.username}')
    
    # Handle form submission (POST request)
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            # Save user data
            user_data = user_form.save(commit=False)
            
            # Log the changes
            changes = []
            if user_data.first_name != user.first_name:
                changes.append(f'first_name: {user.first_name} → {user_data.first_name}')
            if user_data.last_name != user.last_name:
                changes.append(f'last_name: {user.last_name} → {user_data.last_name}')
            if user_data.email != user.email:
                changes.append(f'email: {user.email} → {user_data.email}')
            
            user_data.save()
            profile_form.save()
            
            # Log the update
            if changes:
                logger.info(f'Profile updated for {user.username}: {', '.join(changes)}')
            else:
                logger.info(f'Profile fields updated for {user.username}')
            
            messages.success(
                request, 
                'Your profile has been updated successfully!'
            )
            return redirect('accounts:profile')
        else:
            # Add error messages for form validation failures
            if not user_form.is_valid():
                messages.error(request, 'Please correct the errors in your basic information.')
            if not profile_form.is_valid():
                messages.error(request, 'Please correct the errors in your profile details.')
    else:
        # GET request - initialize forms with current data
        user_form = UserUpdateForm(instance=user)
        profile_form = UserProfileForm(instance=profile)
    
    # Get user's submitted tools with statistics
    submitted_tools = Tool.objects.filter(submitted_by=user).order_by('-created_at')
    
    # Calculate statistics
    total_tools = submitted_tools.count()
    approved_tools = submitted_tools.filter(is_approved=True).count()
    pending_tools = submitted_tools.filter(is_approved=False).count()
    featured_tools = submitted_tools.filter(is_featured=True).count()
    total_views = sum(tool.views_count for tool in submitted_tools)
    
    # Get recent tools (last 5)
    recent_tools = submitted_tools[:5]
    
    context = {
        'profile': profile,
        'submitted_tools': submitted_tools,
        'recent_tools': recent_tools,
        'user_form': user_form,
        'profile_form': profile_form,
        'stats': {
            'total_tools': total_tools,
            'approved_tools': approved_tools,
            'pending_tools': pending_tools,
            'featured_tools': featured_tools,
            'total_views': total_views,
        }
    }
    
    logger.info(f'Profile accessed by: {user.username}')
    return render(request, 'accounts/profile.html', context)


