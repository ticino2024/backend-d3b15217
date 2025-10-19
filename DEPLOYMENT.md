# Deployment Guide

This guide covers different deployment scenarios for the Recipe Sharing Platform API.

## Table of Contents
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Production Deployment](#production-deployment)
- [Database Setup](#database-setup)
- [Monitoring](#monitoring)

## Local Development

### Setup

1. Install Python 3.11+
2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up PostgreSQL and Redis locally
5. Configure `.env` file:
   ```bash
   cp .env.example .env
   # Edit .env with your local configuration
   ```

6. Run migrations:
   ```bash
   alembic upgrade head
   ```

7. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

## Docker Deployment

### Development with Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build
```

### Production Docker

1. Build production image:
   ```bash
   docker build -t recipe-api:latest .
   ```

2. Run with environment variables:
   ```bash
   docker run -d \
     -p 8000:8000 \
     -e DATABASE_URL="postgresql+asyncpg://user:pass@host:5432/db" \
     -e REDIS_URL="redis://host:6379/0" \
     -e SECRET_KEY="your-secret-key" \
     -e ENV="production" \
     -e DEBUG="False" \
     recipe-api:latest
   ```

## Production Deployment

### Prerequisites

- PostgreSQL 15+ (managed or self-hosted)
- Redis 7+ (managed or self-hosted)
- SSL certificate for HTTPS
- Domain name

### Environment Configuration

Create a production `.env` file:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname

# Redis
REDIS_URL=redis://host:6379/0

# Security
SECRET_KEY=<generate-strong-secret-key>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Application
ENV=production
DEBUG=False
LOG_LEVEL=INFO

# CORS
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### Generate Secret Key

```python
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Using a Process Manager (systemd)

Create `/etc/systemd/system/recipe-api.service`:

```ini
[Unit]
Description=Recipe API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/recipe-api
Environment="PATH=/opt/recipe-api/venv/bin"
EnvironmentFile=/opt/recipe-api/.env
ExecStart=/opt/recipe-api/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable recipe-api
sudo systemctl start recipe-api
sudo systemctl status recipe-api
```

### Using Gunicorn + Uvicorn Workers

Install gunicorn:
```bash
pip install gunicorn
```

Run with multiple workers:
```bash
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

### Nginx Configuration

Create `/etc/nginx/sites-available/recipe-api`:

```nginx
upstream recipe_api {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name api.yourdomain.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;
    
    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/api.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.yourdomain.com/privkey.pem;
    
    # Security Headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # Proxy Settings
    location / {
        proxy_pass http://recipe_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support (if needed)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # Health check endpoint
    location /api/v1/health {
        proxy_pass http://recipe_api;
        access_log off;
    }
    
    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
    limit_req zone=api_limit burst=20 nodelay;
}
```

Enable and reload:
```bash
sudo ln -s /etc/nginx/sites-available/recipe-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## Database Setup

### PostgreSQL Configuration

1. Create database and user:
   ```sql
   CREATE DATABASE recipe_db;
   CREATE USER recipe_user WITH PASSWORD 'secure_password';
   GRANT ALL PRIVILEGES ON DATABASE recipe_db TO recipe_user;
   ```

2. Run migrations:
   ```bash
   alembic upgrade head
   ```

### Database Backups

Automated backup script:

```bash
#!/bin/bash
# /opt/scripts/backup-db.sh

BACKUP_DIR="/var/backups/recipe-api"
DATE=$(date +%Y%m%d_%H%M%S)
FILENAME="recipe_db_$DATE.sql.gz"

pg_dump -h localhost -U recipe_user recipe_db | gzip > "$BACKUP_DIR/$FILENAME"

# Keep only last 7 days of backups
find $BACKUP_DIR -name "recipe_db_*.sql.gz" -mtime +7 -delete
```

Add to crontab:
```bash
0 2 * * * /opt/scripts/backup-db.sh
```

## Monitoring

### Health Checks

The API provides a health check endpoint:
```bash
curl http://localhost:8000/api/v1/health
```

### Application Logs

Configure logging in production:

```python
# app/core/config.py
LOG_LEVEL=INFO
```

View logs:
```bash
# Docker
docker-compose logs -f app

# Systemd
journalctl -u recipe-api -f
```

### Monitoring Tools

Consider integrating:
- **Prometheus + Grafana** for metrics
- **Sentry** for error tracking
- **ELK Stack** for log aggregation
- **Datadog** or **New Relic** for APM

### Performance Monitoring

Monitor these metrics:
- Request rate
- Response time (p50, p95, p99)
- Error rate
- Database connection pool usage
- Redis memory usage
- CPU and memory usage

## Scaling

### Horizontal Scaling

1. Deploy multiple API instances behind a load balancer
2. Use a managed PostgreSQL service (AWS RDS, Google Cloud SQL)
3. Use a managed Redis service (AWS ElastiCache, Redis Cloud)

### Database Scaling

- Enable connection pooling
- Add read replicas for read-heavy workloads
- Implement caching with Redis
- Optimize slow queries

### Load Balancer Configuration

Example with HAProxy:

```
frontend api_frontend
    bind *:80
    default_backend api_backend

backend api_backend
    balance roundrobin
    option httpchk GET /api/v1/health
    server api1 10.0.1.10:8000 check
    server api2 10.0.1.11:8000 check
    server api3 10.0.1.12:8000 check
```

## Security Checklist

- [ ] Change default SECRET_KEY
- [ ] Set DEBUG=False in production
- [ ] Configure ALLOWED_ORIGINS properly
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Set up firewall rules
- [ ] Enable database SSL connections
- [ ] Implement rate limiting
- [ ] Regular security updates
- [ ] Monitor for security vulnerabilities
- [ ] Set up automated backups
- [ ] Implement proper logging
- [ ] Configure security headers

## Troubleshooting

### Common Issues

**Database connection errors:**
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -h localhost -U recipe_user -d recipe_db
```

**Redis connection errors:**
```bash
# Check if Redis is running
sudo systemctl status redis

# Test connection
redis-cli ping
```

**Application not starting:**
```bash
# Check logs
journalctl -u recipe-api -n 50

# Verify environment variables
sudo systemctl show recipe-api --property=Environment
```

## Support

For production deployment support:
- Review application logs
- Check database and Redis connectivity
- Verify environment configuration
- Monitor system resources
- Check firewall and network settings
