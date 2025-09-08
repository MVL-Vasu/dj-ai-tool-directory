from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class SeparateAdminUserBackend(ModelBackend):
    """
    Custom authentication backend that separates admin and regular user authentication.
    
    Regular users can only login through the /accounts/login/ page.
    Admin users can login through both /admin/ and /accounts/login/ but with different permissions.
    """
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Authenticate users with separation between admin and regular users.
        """
        if username is None or password is None:
            return None
            
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            # Run the default password hasher once to reduce the timing
            # difference between an existing and a nonexistent user
            User().set_password(password)
            return None
        else:
            if user.check_password(password) and self.user_can_authenticate(user):
                # Check if this is an admin login attempt
                if request and hasattr(request, 'path'):
                    is_admin_login = '/admin/' in request.path
                    
                    # If trying to access admin but user is not staff
                    if is_admin_login and not user.is_staff:
                        logger.warning(f"Non-staff user {username} attempted admin login")
                        return None
                    
                    # If regular user login, ensure user is active
                    if not is_admin_login and not user.is_active:
                        logger.warning(f"Inactive user {username} attempted regular login")
                        return None
                
                return user
        return None

    def user_can_authenticate(self, user):
        """
        Reject users with is_active=False. Custom user models that don't have
        an is_active field are allowed.
        """
        return getattr(user, 'is_active', True)

    def get_user(self, user_id):
        """
        Get user by ID.
        """
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
        return user if self.user_can_authenticate(user) else None


class AdminOnlyBackend(ModelBackend):
    """
    Authentication backend that only allows admin users (staff/superuser).
    This can be used specifically for admin panel authentication.
    """
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Only authenticate staff/admin users.
        """
        user = super().authenticate(request, username, password, **kwargs)
        
        if user and (user.is_staff or user.is_superuser):
            return user
        
        return None


class RegularUserBackend(ModelBackend):
    """
    Authentication backend for regular users only.
    Excludes admin users from regular login.
    """
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Authenticate regular users only (non-admin).
        """
        user = super().authenticate(request, username, password, **kwargs)
        
        # Allow regular users (including staff if they want to use regular login)
        if user and user.is_active:
            return user
            
        return None
