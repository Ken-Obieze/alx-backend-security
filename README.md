# IP Tracking: Security and Analytics

This Django-based project implements a robust IP tracking system for web applications, focusing on security, analytics, and compliance. It includes features like IP logging, blacklisting, geolocation, rate limiting, and anomaly detection — all while respecting privacy regulations like GDPR and CCPA.

---

## Features

- **IP Logging**: Logs every incoming request with IP, timestamp, and path.
- **IP Blacklisting**: Blocks malicious IPs using a dynamic blacklist.
- **Geolocation Analytics**: Enhances logs with country and city data via IP geolocation.
- **Rate Limiting**: Prevents abuse with per-IP request throttling.
- **Anomaly Detection**: Flags suspicious IPs based on traffic patterns and sensitive path access.
- **Privacy Compliance**: Supports anonymization and data retention policies.

---

## Tech Stack

- **Backend**: Django, Celery
- **Database**: SQLite (default) or PostgreSQL
- **Caching**: Redis
- **Geolocation**: ipinfo.io API
- **Rate Limiting**: django-ratelimit
- **Task Scheduling**: django-celery-beat (optional)

---

## Installation

```bash
git clone https://github.com/ken-obieze/alx-backend-security.git
cd alx-backend-security
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## Configuration
1. Environment Variables (optional):
    * IPINFO_TOKEN: Your API token for ipinfo.io
    * DATABASE_URL: PostgreSQL connection string (used SQLite, but would be changing to PostgreSQL for future implementation)

2. Apply Migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```
3. Create Superuser:

```bash
python manage.py createsuperuser
```

## Running Tests
``` bash
coverage run manage.py test
coverage report
coverage html  # optional: view detailed HTML report
```

## Running the App
```bash
python manage.py runserver
```

To start Celery (for anomaly detection):
```bash
celery -A alx_backend_security worker --loglevel=info
```

To start Redis (required for Celery and caching):
```bash
redis-server
```

## Management Commands
Block an IP:

```bash
python manage.py block_ip 192.168.1.1
```

## Security & Compliance
* IPs can be anonymized or truncated before storage.
* Logs are rotated and retention policies can be enforced.
* GDPR/CCPA compliance supported via clear data usage and deletion policies.

## Project Structure
```code
alx_backend_security/
├── ip_tracking/
│   ├── middleware.py
│   ├── models.py
│   ├── views.py
│   ├── tasks.py
│   └── management/commands/block_ip.py
├── alx_backend_security/
│   ├── settings.py
│   └── celery.py
├── manage.py
└── requirements.txt
```