from django.test import TestCase, Client, override_settings
from ip_tracking.models import RequestLog, SuspiciousIP
from ip_tracking.models import BlockedIP
from ip_tracking.tasks import detect_suspicious_ips
from unittest.mock import patch

class GeolocationTest(TestCase):
    @patch('ip_tracking.middleware.requests.get')
    def test_geolocation_logging(self, mock_get):
        mock_get.return_value.json.return_value = {
            'country': 'NG',
            'city': 'Enugu'
        }

        client = Client()
        client.get('/test-path/')

        log = RequestLog.objects.first()
        self.assertEqual(log.country, 'NG')
        self.assertEqual(log.city, 'Enugu')

class IPBlacklistTest(TestCase):
    def test_blocked_ip(self):
        BlockedIP.objects.create(ip_address='127.0.0.1')
        client = Client(REMOTE_ADDR='127.0.0.1')
        response = client.get('/some-path/')
        self.assertEqual(response.status_code, 403)


class IPLoggingTest(TestCase):
    def test_ip_logging(self):
        client = Client()
        response = client.get('/some-path/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(RequestLog.objects.exists())

class RateLimitTest(TestCase):
    def test_rate_limit_anonymous(self):
        client = Client()
        for _ in range(6):  # 5 allowed, 6th should be blocked
            response = client.get('/login/')
        self.assertEqual(response.status_code, 429)  # Too Many Requests

class AnomalyDetectionTest(TestCase):
    def test_detect_suspicious_ip(self):
        ip = '192.168.1.100'
        for _ in range(101):
            RequestLog.objects.create(
                ip_address=ip,
                timestamp=now(),
                path='/home'
            )

        detect_suspicious_ips()

        suspicious = SuspiciousIP.objects.filter(ip_address=ip).first()
        self.assertIsNotNone(suspicious)
        self.assertIn('High request volume', suspicious.reason)