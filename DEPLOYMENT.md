# Bill Webapp - Deployment Guide

Hướng dẫn triển khai ứng dụng Bill Webapp lên môi trường production tại https://bill.aeseo1.org

## Mục lục

1. [Cấu hình môi trường](#cấu-hình-môi-trường)
2. [Build Frontend](#build-frontend)
3. [Khởi động Backend](#khởi-động-backend)
4. [Cấu hình NGINX](#cấu-hình-nginx)
5. [SSL Certificate](#ssl-certificate)
6. [Quản lý Process](#quản-lý-process)

---

## Cấu hình môi trường

### Backend Environment

Đã tạo 2 file cấu hình cho backend:

#### Development: `backend/.env.development`
```env
FLASK_ENV=development
SECRET_KEY=dev-secret-key-change-in-production
JWT_SECRET_KEY=dev-jwt-secret-key
DATABASE_URI=sqlite:///bill_webapp.db
CORS_ORIGINS=http://localhost:5173,http://localhost:5174,http://localhost:5175
PORT=5004
USE_REALTIME_EXCHANGE_RATE=true
```

#### Production: `backend/.env.production`
```env
FLASK_ENV=production
SECRET_KEY=your-production-secret-key-here-change-me
JWT_SECRET_KEY=your-production-jwt-secret-key-here-change-me
DATABASE_URI=sqlite:///bill_webapp_production.db
CORS_ORIGINS=https://bill.aeseo1.org,http://localhost:5173,http://localhost:5174,http://localhost:5175
PORT=5004
USE_REALTIME_EXCHANGE_RATE=true
```

**⚠️ QUAN TRỌNG:** Trước khi deploy production, hãy thay đổi:
- `SECRET_KEY` - Tạo chuỗi random mạnh
- `JWT_SECRET_KEY` - Tạo chuỗi random mạnh khác

Tạo secret keys mạnh:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### Frontend Environment

Đã tạo 2 file cấu hình cho frontend:

#### Development: `frontend/.env.development`
```env
VITE_API_URL=http://localhost:5004/api
VITE_ENV=development
```

#### Production: `frontend/.env.production`
```env
VITE_API_URL=https://bill.aeseo1.org/api
VITE_ENV=production
```

---

## Build Frontend

### Development Build
```bash
cd frontend
npm install
npm run build:dev
```

### Production Build
```bash
cd frontend
npm install
npm run build
```

Frontend sẽ được build vào thư mục `frontend/dist/`

### Test Build Locally
```bash
npm run preview
```

---

## Khởi động Backend

### Option 1: Development Mode (Local Testing)
```bash
cd backend
pip install -r requirements.txt
python run_dev.py
```

### Option 2: Production Mode (Flask Built-in Server - NOT RECOMMENDED)
```bash
cd backend
python run_prod.py
```

⚠️ **Không sử dụng Flask built-in server cho production thực tế!**

### Option 3: Production Mode (Gunicorn - RECOMMENDED)

Cài đặt Gunicorn:
```bash
cd backend
pip install gunicorn python-dotenv
```

Khởi động với Gunicorn:
```bash
# Load production environment và start
export $(cat .env.production | xargs) && gunicorn -c gunicorn_config.py "app:create_app('production')"
```

Hoặc tạo script khởi động `backend/start_prod.sh`:
```bash
#!/bin/bash
cd "$(dirname "$0")"
export $(cat .env.production | xargs)
gunicorn -c gunicorn_config.py "app:create_app('production')"
```

Chmod và chạy:
```bash
chmod +x backend/start_prod.sh
./backend/start_prod.sh
```

---

## Cấu hình NGINX

### Setup NGINX làm Reverse Proxy

Tạo file config: `/etc/nginx/sites-available/bill.aeseo1.org`

```nginx
# Upstream backend
upstream bill_backend {
    server 127.0.0.1:5004;
}

# HTTP - Redirect to HTTPS
server {
    listen 80;
    server_name bill.aeseo1.org;

    # Redirect all HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

# HTTPS
server {
    listen 443 ssl http2;
    server_name bill.aeseo1.org;

    # SSL Certificates (sẽ cấu hình sau với Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/bill.aeseo1.org/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/bill.aeseo1.org/privkey.pem;

    # SSL Configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Root directory cho static files (frontend build)
    root /var/www/bill.aeseo1.org;
    index index.html;

    # Logs
    access_log /var/log/nginx/bill_access.log;
    error_log /var/log/nginx/bill_error.log;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/json;

    # API endpoints - Proxy to Flask backend
    location /api/ {
        proxy_pass http://bill_backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Health check endpoint
    location /health {
        proxy_pass http://bill_backend;
        access_log off;
    }

    # Frontend - Single Page Application
    location / {
        try_files $uri $uri/ /index.html;

        # Cache static assets
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        # Don't cache index.html
        location = /index.html {
            add_header Cache-Control "no-cache, no-store, must-revalidate";
        }
    }

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
}
```

### Enable site và restart NGINX

```bash
# Tạo thư mục cho static files
sudo mkdir -p /var/www/bill.aeseo1.org

# Copy frontend build vào thư mục
sudo cp -r frontend/dist/* /var/www/bill.aeseo1.org/

# Enable site
sudo ln -s /etc/nginx/sites-available/bill.aeseo1.org /etc/nginx/sites-enabled/

# Test config
sudo nginx -t

# Restart NGINX
sudo systemctl restart nginx
```

---

## SSL Certificate

### Setup Let's Encrypt SSL Certificate

```bash
# Cài đặt Certbot
sudo apt update
sudo apt install certbot python3-certbot-nginx

# Obtain certificate cho domain
sudo certbot --nginx -d bill.aeseo1.org

# Follow prompts:
# - Enter email
# - Agree to Terms of Service
# - Choose whether to share email
# - Choose to redirect HTTP to HTTPS (recommended)
```

Certbot sẽ tự động:
- Tạo SSL certificates
- Cập nhật NGINX config
- Setup auto-renewal

### Test auto-renewal
```bash
sudo certbot renew --dry-run
```

### Manual renewal (nếu cần)
```bash
sudo certbot renew
```

---

## Quản lý Process

### Option 1: Systemd Service (Recommended)

Tạo file service: `/etc/systemd/system/bill-webapp.service`

```ini
[Unit]
Description=Bill Webapp Backend
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/path/to/bill-webapp/backend
Environment="PATH=/path/to/bill-webapp/venv/bin"
EnvironmentFile=/path/to/bill-webapp/backend/.env.production
ExecStart=/path/to/bill-webapp/venv/bin/gunicorn -c gunicorn_config.py "app:create_app('production')"
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Lưu ý:** Thay `/path/to/bill-webapp` bằng đường dẫn thực tế!

Enable và start service:
```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service (auto-start on boot)
sudo systemctl enable bill-webapp

# Start service
sudo systemctl start bill-webapp

# Check status
sudo systemctl status bill-webapp

# View logs
sudo journalctl -u bill-webapp -f
```

Quản lý service:
```bash
# Stop
sudo systemctl stop bill-webapp

# Restart
sudo systemctl restart bill-webapp

# Reload (graceful restart)
sudo systemctl reload bill-webapp
```

### Option 2: PM2 (Alternative)

Cài đặt PM2:
```bash
npm install -g pm2
```

Tạo file `ecosystem.config.js`:
```javascript
module.exports = {
  apps: [{
    name: 'bill-webapp',
    cwd: './backend',
    script: './venv/bin/gunicorn',
    args: '-c gunicorn_config.py "app:create_app(\'production\')"',
    env_file: './backend/.env.production',
    instances: 1,
    autorestart: true,
    watch: false,
    max_memory_restart: '1G',
  }]
};
```

Quản lý với PM2:
```bash
# Start
pm2 start ecosystem.config.js

# Status
pm2 status

# Logs
pm2 logs bill-webapp

# Restart
pm2 restart bill-webapp

# Stop
pm2 stop bill-webapp

# Auto-start on boot
pm2 startup
pm2 save
```

---

## Quick Deployment Checklist

### Lần đầu deploy:

- [ ] Update `SECRET_KEY` và `JWT_SECRET_KEY` trong `backend/.env.production`
- [ ] Build frontend: `cd frontend && npm run build`
- [ ] Copy frontend build: `sudo cp -r frontend/dist/* /var/www/bill.aeseo1.org/`
- [ ] Cài đặt backend dependencies: `cd backend && pip install -r requirements.txt gunicorn python-dotenv`
- [ ] Setup systemd service hoặc PM2
- [ ] Configure NGINX
- [ ] Setup SSL với Let's Encrypt
- [ ] Start backend service
- [ ] Restart NGINX
- [ ] Test website tại https://bill.aeseo1.org

### Update code sau này:

```bash
# 1. Pull latest code
git pull

# 2. Update frontend
cd frontend
npm install
npm run build
sudo cp -r dist/* /var/www/bill.aeseo1.org/

# 3. Update backend
cd ../backend
pip install -r requirements.txt
sudo systemctl restart bill-webapp

# 4. Clear NGINX cache (nếu có)
sudo nginx -s reload
```

---

## Troubleshooting

### Backend không start
```bash
# Check logs
sudo journalctl -u bill-webapp -n 50

# Check port đã được sử dụng chưa
sudo lsof -i :5004

# Test backend trực tiếp
cd backend
python run_prod.py
```

### Frontend không load
```bash
# Check NGINX logs
sudo tail -f /var/log/nginx/bill_error.log

# Check file permissions
ls -la /var/www/bill.aeseo1.org/

# Test NGINX config
sudo nginx -t
```

### CORS errors
- Kiểm tra `CORS_ORIGINS` trong `backend/.env.production`
- Phải có `https://bill.aeseo1.org` trong list
- Restart backend sau khi thay đổi

### SSL errors
```bash
# Check certificate
sudo certbot certificates

# Renew if needed
sudo certbot renew --force-renewal
```

---

## Development vs Production

### Development (Local)
```bash
# Terminal 1 - Backend
cd backend
python run_dev.py

# Terminal 2 - Frontend
cd frontend
npm run dev
```
Access: http://localhost:5173

### Production
- Backend: Systemd service với Gunicorn
- Frontend: Static files served by NGINX
- Access: https://bill.aeseo1.org

---

## Monitoring

### Health Check
```bash
curl https://bill.aeseo1.org/health
```

### Backend Logs
```bash
sudo journalctl -u bill-webapp -f
```

### NGINX Logs
```bash
# Access logs
sudo tail -f /var/log/nginx/bill_access.log

# Error logs
sudo tail -f /var/log/nginx/bill_error.log
```

### Database Backup (Important!)
```bash
# Backup production database
cp backend/bill_webapp_production.db backups/bill_webapp_$(date +%Y%m%d_%H%M%S).db

# Setup automatic backup (crontab)
# Add to crontab: crontab -e
# 0 2 * * * /path/to/backup_script.sh
```

---

## Support

Nếu có vấn đề, kiểm tra:
1. Backend logs: `sudo journalctl -u bill-webapp`
2. NGINX logs: `/var/log/nginx/bill_error.log`
3. File permissions trong `/var/www/bill.aeseo1.org/`
4. CORS configuration trong `.env.production`
5. SSL certificate status: `sudo certbot certificates`
