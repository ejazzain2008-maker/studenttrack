from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.contrib import messages

def admin_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if request.user.is_authenticated and (request.user.role == 'ADMIN' or request.user.is_superuser):
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. You do not have administrator privileges.")
        return redirect('dashboard')
    return _wrapped_view
