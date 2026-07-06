from .models import ActivityLog

class UserActivityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Only log after successful response and for authenticated users
        if request.user.is_authenticated:
            path = request.path
            # Ignore static, media, admin-internal-js, and debug requests
            if not any(path.startswith(prefix) for prefix in ['/static/', '/media/', '/admin/jsi18n/']):
                # We can log simple page accesses here, keeping logs concise
                # Avoid logging AJAX or search endpoints to reduce noise
                if request.method == 'GET' and not path.startswith('/search') and not path.startswith('/notifications/unread-count'):
                    # Save a page view action
                    ip = self.get_client_ip(request)
                    ActivityLog.objects.create(
                        user=request.user,
                        action=f"Visited page: {path}",
                        ip_address=ip
                    )
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
