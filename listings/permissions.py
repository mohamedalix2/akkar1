from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.http import JsonResponse


def is_admin(user):
    """Check if user is admin (staff member)"""
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def is_agent(user):
    """Check if user has agent profile"""
    return user.is_authenticated and hasattr(user, 'agent_profile') and user.agent_profile is not None


def is_admin_or_agent(user):
    """Check if user is admin or agent"""
    return is_admin(user) or is_agent(user)


def admin_required(view_func):
    """Decorator that requires admin (staff) access"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'يجب تسجيل الدخول للوصول لهذه الصفحة')
            return redirect('listings:admin_login')
        if not request.user.is_staff:
            messages.error(request, 'ليس لديك صلاحية للوصول لهذه الصفحة')
            return redirect('listings:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def agent_required(view_func):
    """Decorator that requires agent profile"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'يجب تسجيل الدخول للوصول لهذه الصفحة')
            return redirect('listings:agent_login')
        if not hasattr(request.user, 'agent_profile') or request.user.agent_profile is None:
            messages.error(request, 'ليس لديك صلاحية الوكيل للوصول لهذه الصفحة')
            return redirect('listings:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_or_agent_required(view_func):
    """Decorator that requires admin or agent access"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'يجب تسجيل الدخول للوصول لهذه الصفحة')
            return redirect('listings:agent_login')
        if not is_admin_or_agent(request.user):
            messages.error(request, 'ليس لديك صلاحية للوصول لهذه الصفحة')
            return redirect('listings:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def guest_required(view_func):
    """Decorator that redirects authenticated users"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if is_admin(request.user):
                return redirect('listings:admin_overview')
            elif is_agent(request.user):
                return redirect('listings:agent_dashboard')
            return redirect('listings:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def can_edit_property(user, property_obj):
    """Check if user can edit a specific property"""
    if is_admin(user):
        return True
    if is_agent(user) and property_obj.agent == user.agent_profile:
        return True
    return False


def can_delete_property(user, property_obj):
    """Check if user can delete a specific property"""
    if is_admin(user):
        return True
    if is_agent(user) and property_obj.agent == user.agent_profile:
        return True
    return False


def can_view_inquiries(user):
    """Check if user can view inquiries"""
    return is_admin(user)


def can_manage_agents(user):
    """Check if user can manage agents"""
    return is_admin(user)