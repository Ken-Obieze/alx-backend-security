from celery import shared_task
from django.utils.timezone import now, timedelta
from ip_tracking.models import RequestLog, SuspiciousIP

@shared_task
def detect_suspicious_ips():
    one_hour_ago = now() - timedelta(hours=1)
    logs = RequestLog.objects.filter(timestamp__gte=one_hour_ago)

    ip_counts = {}
    for log in logs:
        ip = log.ip_address
        ip_counts.setdefault(ip, {'count': 0, 'paths': []})
        ip_counts[ip]['count'] += 1
        ip_counts[ip]['paths'].append(log.path)

    for ip, data in ip_counts.items():
        reasons = []
        if data['count'] > 100:
            reasons.append(f"High request volume: {data['count']} in last hour")
        if any(path in ['/admin', '/login'] for path in data['paths']):
            reasons.append("Accessed sensitive paths")

        if reasons:
            SuspiciousIP.objects.update_or_create(
                ip_address=ip,
                defaults={'reason': "; ".join(reasons)}
            )
