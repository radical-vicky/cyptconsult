from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied

def subscription_required(plan_types=None):
    def decorator(view_func):
        def wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                raise PermissionDenied
            if plan_types and request.user.subscription_plan not in plan_types:
                raise PermissionDenied
            return view_func(request, *args, **kwargs)
        return wrapped_view
    return decorator

def subscription_not_required(view_func):
    return view_func