# AniFight Deployment Guide for questiz.com

This guide covers deploying AniFight to your AlmaLinux server at questiz.com with the project located at `/home/AniFight/`.

## Prerequisites

- AlmaLinux server with root/sudo access
- Domain: questiz.com pointing to your server
- PostgreSQL 15+
- Python 3.9+
- Node.js 18+
- Nginx (web server)
- Supervisor or systemd (for process management)

## Server Setup

### 1. Install System Dependencies

```bash
# Update system
sudo dnf update -y

# Install Python and PostgreSQL
sudo dnf install -y python3 python3-pip python3-devel postgresql-server postgresql-devel gcc

# Install Node.js 18+
sudo dnf module install -y nodejs:18

# Install Nginx
sudo dnf install -y nginx

# Install Supervisor
sudo dnf install -y supervisor
```

### 2. Setup PostgreSQL

```bash
# Initialize PostgreSQL (if not already done)
sudo postgresql-setup --initdb

# Start and enable PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database and user
sudo -u postgres psql
```

In PostgreSQL shell:
```sql
CREATE DATABASE anifight_db;
CREATE USER anifight_user WITH PASSWORD 'your-secure-password';
ALTER ROLE anifight_user SET client_encoding TO 'utf8';
ALTER ROLE anifight_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE anifight_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE anifight_db TO anifight_user;
\q
```

### 3. Clone Repository

```bash
cd /home
git clone https://github.com/YOUR_USERNAME/AniFight.git
cd AniFight
```

## Backend Setup

### 1. Create Python Virtual Environment

```bash
cd /home/AniFight/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
# Create .env file
cp .env.example .env
nano .env
```

Update `/home/AniFight/backend/.env`:
```env
DJANGO_SECRET_KEY=your-very-long-random-secret-key-generate-new-one
DEBUG=False
ALLOWED_HOSTS=questiz.com,www.questiz.com

DB_NAME=anifight_db
DB_USER=anifight_user
DB_PASSWORD=your-secure-password
DB_HOST=localhost
DB_PORT=5432

CORS_ALLOWED_ORIGINS=https://questiz.com,https://www.questiz.com
CSRF_TRUSTED_ORIGINS=https://questiz.com,https://www.questiz.com
```

**Generate a secure SECRET_KEY:**
```bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

### 3. Run Database Migrations

```bash
source venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

### 4. Load Initial Data (Optional)

```bash
python manage.py seed_default_data
python manage.py load_top3_anime
```

### 5. Setup Gunicorn (WSGI Server)

Install Gunicorn:
```bash
pip install gunicorn
```

Create Gunicorn systemd service:
```bash
sudo nano /etc/systemd/system/anifight.service
```

Add:
```ini
[Unit]
Description=AniFight Gunicorn Service
After=network.target

[Service]
User=root
Group=root
WorkingDirectory=/home/AniFight/backend
Environment="PATH=/home/AniFight/backend/venv/bin"
EnvironmentFile=/home/AniFight/backend/.env
ExecStart=/home/AniFight/backend/venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/home/AniFight/backend/anifight.sock \
    --timeout 120 \
    anifight.wsgi:application

[Install]
WantedBy=multi-user.target
```

Start and enable service:
```bash
sudo systemctl start anifight
sudo systemctl enable anifight
sudo systemctl status anifight
```

## Frontend Setup

### 1. Install Dependencies

```bash
cd /home/AniFight/frontend
npm install
```

### 2. Configure Environment

```bash
cp .env.example .env
nano .env
```

Update `/home/AniFight/frontend/.env`:
```env
VITE_API_URL=https://questiz.com/api
```

### 3. Build for Production

```bash
npm run build
```

This creates optimized static files in `/home/AniFight/frontend/dist/`

## Nginx Configuration

### 1. Create Nginx Configuration

```bash
sudo nano /etc/nginx/conf.d/anifight.conf
```

Add:
```nginx
# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name questiz.com www.questiz.com;
    return 301 https://$server_name$request_uri;
}

# HTTPS Configuration
server {
    listen 443 ssl http2;
    server_name questiz.com www.questiz.com;

    # SSL Certificate paths (update with your actual cert paths)
    ssl_certificate /etc/ssl/certs/questiz.com.crt;
    ssl_certificate_key /etc/ssl/private/questiz.com.key;

    # SSL Configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Frontend - Serve React App
    location / {
        root /home/AniFight/frontend/dist;
        try_files $uri $uri/ /index.html;

        # Cache static assets
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }

    # Backend API - Proxy to Gunicorn
    location /api/ {
        proxy_pass http://unix:/home/AniFight/backend/anifight.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }

    # Django Admin
    location /admin/ {
        proxy_pass http://unix:/home/AniFight/backend/anifight.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Django Static Files
    location /static/ {
        alias /home/AniFight/backend/staticfiles/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Django Media Files
    location /media/ {
        alias /home/AniFight/backend/media/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Security Headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Max upload size for character images
    client_max_body_size 10M;
}
```

### 2. Test and Restart Nginx

```bash
# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
sudo systemctl enable nginx
```

## SSL/TLS Certificate Setup

### Option 1: Let's Encrypt (Free)

```bash
# Install Certbot
sudo dnf install -y certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d questiz.com -d www.questiz.com

# Auto-renewal is configured automatically
sudo certbot renew --dry-run
```

### Option 2: Existing Certificate

Place your certificate files:
- Certificate: `/etc/ssl/certs/questiz.com.crt`
- Private Key: `/etc/ssl/private/questiz.com.key`

Update the paths in Nginx configuration accordingly.

## Firewall Configuration

```bash
# Allow HTTP and HTTPS
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

## Post-Deployment

### 1. Verify Services

```bash
# Check backend
sudo systemctl status anifight

# Check Nginx
sudo systemctl status nginx

# Check PostgreSQL
sudo systemctl status postgresql
```

### 2. Access Admin Panel

Visit: https://questiz.com/admin

Login with the superuser credentials you created earlier.

### 3. Import Data

Use the Django admin to import anime and character data via CSV:
- Navigate to https://questiz.com/admin
- Go to "Animes" or "Characters"
- Click "Import" and upload CSV files

### 4. Test the Application

Visit: https://questiz.com

## Updating the Application

### Backend Updates

```bash
cd /home/AniFight
git pull origin main

cd backend
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput

sudo systemctl restart anifight
```

### Frontend Updates

```bash
cd /home/AniFight
git pull origin main

cd frontend
npm install
npm run build

sudo systemctl reload nginx
```

## Logs and Troubleshooting

### View Backend Logs

```bash
# Gunicorn service logs
sudo journalctl -u anifight -f

# Nginx error logs
sudo tail -f /var/log/nginx/error.log

# Nginx access logs
sudo tail -f /var/log/nginx/access.log
```

### Common Issues

**1. 502 Bad Gateway**
- Check if Gunicorn is running: `sudo systemctl status anifight`
- Check socket file exists: `ls -l /home/AniFight/backend/anifight.sock`
- Check Nginx error logs

**2. Static files not loading**
- Run `python manage.py collectstatic --noinput`
- Check Nginx static file paths

**3. Database connection errors**
- Verify PostgreSQL is running: `sudo systemctl status postgresql`
- Check database credentials in `.env`
- Ensure database exists and user has permissions

**4. CORS errors**
- Verify `CORS_ALLOWED_ORIGINS` in backend `.env` includes your domain
- Verify `CSRF_TRUSTED_ORIGINS` includes your domain

## Security Checklist

- [ ] DEBUG=False in production
- [ ] Strong SECRET_KEY generated
- [ ] Database password is secure
- [ ] SSL/TLS certificate installed
- [ ] Firewall configured (only ports 80, 443, 22 open)
- [ ] Regular backups configured
- [ ] Keep system and packages updated

## Backup Strategy

### Database Backup

```bash
# Manual backup
sudo -u postgres pg_dump anifight_db > /home/backups/anifight_$(date +%Y%m%d).sql

# Restore
sudo -u postgres psql anifight_db < /home/backups/anifight_20250101.sql
```

### Automated Backups (Cron)

```bash
sudo crontab -e
```

Add:
```
# Daily database backup at 2 AM
0 2 * * * sudo -u postgres pg_dump anifight_db > /home/backups/anifight_$(date +\%Y\%m\%d).sql

# Keep only last 7 days
0 3 * * * find /home/backups/ -name "anifight_*.sql" -mtime +7 -delete
```

## Support

For issues, check:
- Backend logs: `sudo journalctl -u anifight -f`
- Nginx logs: `/var/log/nginx/error.log`
- Application documentation in `/home/AniFight/README.md`
