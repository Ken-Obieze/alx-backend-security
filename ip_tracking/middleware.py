import requests
from django.core.cache import cache
from .models import RequestLog, BlockedIP
from django.utils.timezone import now
from django.http import HttpResponseForbidden

class IPLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip = self.get_client_ip(request)

        if BlockedIP.objects.filter(ip_address=ip).exists():
            return HttpResponseForbidden("Access denied.")

        geo = self.get_geolocation(ip)
        RequestLog.objects.create(
            ip_address=ip,
            timestamp=now(),
            path=request.path,
            country=geo.get('country'),
            city=geo.get('city')
        )
        return self.get_response(request)

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        return x_forwarded_for.split(',')[0] if x_forwarded_for else request.META.get('REMOTE_ADDR')

    def get_geolocation(self, ip):
        cached = cache.get(ip)
        if cached:
            return cached

        try:
            response = requests.get(f"https://ipinfo.io/{ip}/json")
            data = response.json()
            geo = {
                'country': data.get('country'),
                'city': data.get('city')
            }
            cache.set(ip, geo, timeout=86400)  # Cache for 24 hours
            return geo
        except Exception:
            return {'country': None, 'city': None}
