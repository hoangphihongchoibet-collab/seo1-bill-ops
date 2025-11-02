# Quick Start Guide - Bill Webapp

## Chạy Local Development (5 phút)

### Cách 1: Sử dụng deploy script (Dễ nhất)

```bash
# 1. Build và setup
./deploy.sh dev

# 2. Terminal 1 - Backend
cd backend
source venv/bin/activate
python run_dev.py

# 3. Terminal 2 - Frontend
cd frontend
npm run dev
```

Mở http://localhost:5173

### Cách 2: Manual

```bash
# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run_dev.py

# Frontend (terminal mới)
cd frontend
npm install
npm run dev
```

---

## Deploy Production (15 phút)

### Bước 1: Chuẩn bị

```bash
# Clone code lên server
git clone <your-repo> /var/www/bill-webapp
cd /var/www/bill-webapp

# Build
./deploy.sh prod
```

### Bước 2: Update Secret Keys ⚠️

```bash
# Generate keys
python3 -c "import secrets; print(secrets.token_hex(32))"

# Edit file
nano backend/.env.production

# Thay đổi:
# SECRET_KEY=<key-vừa-generate>
# JWT_SECRET_KEY=<key-khác-vừa-generate>
```

### Bước 3: Deploy Frontend

```bash
sudo mkdir -p /var/www/bill.aeseo1.org
sudo cp -r frontend/dist/* /var/www/bill.aeseo1.org/
sudo chown -R www-data:www-data /var/www/bill.aeseo1.org
```

### Bước 4: Setup Backend Service

```bash
# Tạo systemd service
sudo nano /etc/systemd/system/bill-webapp.service
```

Paste nội dung (thay `/var/www/bill-webapp` nếu khác):

```ini
[Unit]
Description=Bill Webapp Backend
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/var/www/bill-webapp/backend
Environment="PATH=/var/www/bill-webapp/backend/venv/bin"
EnvironmentFile=/var/www/bill-webapp/backend/.env.production
ExecStart=/var/www/bill-webapp/backend/venv/bin/gunicorn -c gunicorn_config.py "app:create_app('production')"
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
# Enable và start
sudo systemctl daemon-reload
sudo systemctl enable bill-webapp
sudo systemctl start bill-webapp
sudo systemctl status bill-webapp
```

### Bước 5: Setup NGINX

```bash
sudo nano /etc/nginx/sites-available/bill.aeseo1.org
```

Paste config (xem DEPLOYMENT.md cho full config) - Phần quan trọng:

```nginx
upstream bill_backend {
    server 127.0.0.1:5004;
}

server {
    listen 80;
    server_name bill.aeseo1.org;

    root /var/www/bill.aeseo1.org;
    index index.html;

    location /api/ {
        proxy_pass http://bill_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/bill.aeseo1.org /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Bước 6: Setup SSL

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d bill.aeseo1.org

# Test auto-renewal
sudo certbot renew --dry-run
```

### Bước 7: Verify

```bash
# Health check
curl https://bill.aeseo1.org/health

# Should return: {"status":"healthy"}

# Check logs
sudo journalctl -u bill-webapp -n 50
sudo tail -f /var/log/nginx/bill_access.log
```

✅ Done! Truy cập https://bill.aeseo1.org

---

## Update Code Sau Này

```bash
cd /var/www/bill-webapp
git pull

# Update frontend
cd frontend
npm install
npm run build
sudo cp -r dist/* /var/www/bill.aeseo1.org/

# Update backend
cd ../backend
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart bill-webapp

# Clear cache
sudo systemctl reload nginx
```

---

## Troubleshooting Nhanh

### Backend không chạy
```bash
# Xem logs
sudo journalctl -u bill-webapp -n 100

# Test manual
cd /var/www/bill-webapp/backend
source venv/bin/activate
export $(cat .env.production | xargs)
python run_prod.py
```

### Frontend 404
```bash
# Check files
ls -la /var/www/bill.aeseo1.org/

# Check NGINX
sudo nginx -t
sudo tail -f /var/log/nginx/bill_error.log
```

### CORS Error
```bash
# Check backend CORS
cat /var/www/bill-webapp/backend/.env.production | grep CORS

# Phải có: CORS_ORIGINS=https://bill.aeseo1.org,...

# Restart backend
sudo systemctl restart bill-webapp
```

### SSL Error
```bash
sudo certbot certificates
sudo certbot renew --force-renewal
```

---

## Useful Commands

```bash
# Backend service
sudo systemctl status bill-webapp    # Check status
sudo systemctl restart bill-webapp   # Restart
sudo systemctl stop bill-webapp      # Stop
sudo journalctl -u bill-webapp -f    # Live logs

# NGINX
sudo nginx -t                        # Test config
sudo systemctl restart nginx         # Restart
sudo tail -f /var/log/nginx/bill_error.log  # Logs

# Database backup
cp /var/www/bill-webapp/backend/bill_webapp_production.db ~/backups/backup_$(date +%Y%m%d).db
```

---

## Default Credentials (Nếu có auth)

Xem trong database hoặc backend code để tạo admin user đầu tiên.

---

## Support

- Full docs: [DEPLOYMENT.md](DEPLOYMENT.md)
- README: [README.md](README.md)
- Health check: https://bill.aeseo1.org/health
