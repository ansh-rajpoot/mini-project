from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(*allowed_roles):
    """
    Decorator for views that checks if the user has at least one of the allowed roles.
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped_view(request, *args, **kwargs):
            if request.user.role in allowed_roles or request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            
            messages.error(request, "You do not have permission to access this portal page.")
            # Redirect to their appropriate dashboard
            if request.user.is_student:
                return redirect('students:dashboard')
            elif request.user.is_officer:
                return redirect('analytics:officer_dashboard')
            elif request.user.is_admin_user:
                return redirect('core:admin_panel_dashboard')
            return redirect('core:landing')
        return _wrapped_view
    return decorator


def student_required(view_func):
    return role_required('STUDENT')(view_func)


def officer_required(view_func):
    return role_required('OFFICER', 'ADMIN')(view_func)


def admin_required(view_func):
    return role_required('ADMIN')(view_func)
