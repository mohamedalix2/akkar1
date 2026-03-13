"""
Custom authentication backends for the real estate system.
Supports multiple authentication methods: username, email
"""
from django.contrib.auth.backends import BaseBackend
from django.contrib.auth import get_user_model
from listings.models import Agent

User = get_user_model()


class EmailBackend(BaseBackend):
    """
    Authentication backend that allows users to login with email
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        
        try:
            # Try to find user by username or email
            if '@' in username:
                user = User.objects.get(email=username)
            else:
                user = User.objects.get(username=username)
        except User.DoesNotExist:
            return None
        
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def user_can_authenticate(self, user):
        """Reject inactive users"""
        is_active = getattr(user, 'is_active', None)
        return is_active is not False

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None


class AgentBackend(BaseBackend):
    """
    Custom authentication backend that checks for agent profile
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return None
        
        if not user.check_password(password):
            return None
        
        if not self.user_can_authenticate(user):
            return None
            
        # Check if user has agent profile
        if not hasattr(user, 'agent_profile') or user.agent_profile is None:
            return None
            
        return user

    def user_can_authenticate(self, user):
        return user.is_active and hasattr(user, 'agent_profile')