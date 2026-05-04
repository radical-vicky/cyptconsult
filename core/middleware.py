from django.utils import timezone
from accounts.models import UserActivityLog

class ActivityLogMiddleware:
    """Middleware to log user activities"""
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Log page views for authenticated users (optional - can be commented out if causing issues)
        if request.user.is_authenticated and request.method == 'GET':
            try:
                # Don't log admin or static paths
                if not request.path.startswith('/admin/') and not request.path.startswith('/static/'):
                    UserActivityLog.objects.create(
                        user=request.user,
                        activity_type='page_view',
                        description=f'Viewed {request.path}',
                        ip_address=self.get_client_ip(request),
                        user_agent=request.META.get('HTTP_USER_AGENT', '')[:500]
                    )
            except Exception:
                # Silently fail if logging fails
                pass
        
        return response
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip