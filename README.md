# Bill Webapp - Tool Tạo Phiếu Thanh Toán

Ứng dụng web tạo phiếu thanh toán tự động từ file CSV, hỗ trợ quản lý Brandcode và theo dõi logs.

## Tính năng

- ✅ Upload và xử lý file CSV
- ✅ Tạo phiếu thanh toán tự động
- ✅ Quản lý Brandcode mapping
- ✅ Theo dõi activity logs
- ✅ Inline editing cho các field
- ✅ Tự động tính toán tiền tệ và thời gian
- ✅ Lưu trữ dữ liệu tự động với localStorage
- ✅ Giao diện crypto-style hiện đại

## Tech Stack

### Frontend
- React 19
- React Router 7
- Vite 7
- Tailwind CSS 4
- Axios
- Lucide Icons

### Backend
- Flask 3.0
- SQLAlchemy
- Flask-JWT-Extended
- Flask-CORS
- Pandas
- SQLite

## Cấu trúc thư mục

```
bill-webapp/
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API services
│   │   └── utils/         # Utilities
│   ├── .env.development   # Dev environment
│   ├── .env.production    # Production environment
│   └── package.json
│
├── backend/               # Flask backend
│   ├── routes/           # API routes
│   ├── models/           # Database models
│   ├── utils/            # Utilities
│   ├── database/         # Database config
│   ├── .env.development  # Dev environment
│   ├── .env.production   # Production environment
│   ├── run_dev.py        # Dev server
│   ├── run_prod.py       # Production server
│   ├── gunicorn_config.py # Gunicorn config
│   └── requirements.txt
│
├── data/                 # CSV data files
├── deploy.sh             # Deployment script
├── DEPLOYMENT.md         # Deployment guide
└── README.md            # This file
```

## Quick Start

### Development Mode

#### Option 1: Sử dụng deploy script (Recommended)

```bash
# Build và chuẩn bị
./deploy.sh dev

# Terminal 1 - Start backend
cd backend
source venv/bin/activate
python run_dev.py

# Terminal 2 - Start frontend
cd frontend
npm run dev
```

#### Option 2: Manual setup

**Backend:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run_dev.py
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Truy cập: http://localhost:5173

### Production Mode

Xem hướng dẫn chi tiết trong [DEPLOYMENT.md](DEPLOYMENT.md)

**Quick production setup:**
```bash
# Build và chuẩn bị
./deploy.sh prod

# Làm theo hướng dẫn được in ra
```

## Environment Variables

### Backend

**Development** (`.env.development`):
- `FLASK_ENV=development`
- `DATABASE_URI=sqlite:///bill_webapp.db`
- `CORS_ORIGINS=http://localhost:5173,...`
- `PORT=5004`

**Production** (`.env.production`):
- `FLASK_ENV=production`
- `SECRET_KEY=your-secret-key` ⚠️ **Phải thay đổi!**
- `JWT_SECRET_KEY=your-jwt-key` ⚠️ **Phải thay đổi!**
- `DATABASE_URI=sqlite:///bill_webapp_production.db`
- `CORS_ORIGINS=https://bill.aeseo1.org,...`
- `PORT=5004`

### Frontend

**Development** (`.env.development`):
- `VITE_API_URL=http://localhost:5004/api`

**Production** (`.env.production`):
- `VITE_API_URL=https://bill.aeseo1.org/api`

## API Endpoints

### Upload & Invoices
- `POST /api/upload/validate` - Validate CSV file
- `POST /api/invoices` - Create invoice
- `GET /api/invoices` - Get all invoices
- `GET /api/invoices/{id}` - Get invoice by ID
- `DELETE /api/invoices/{id}` - Delete invoice

### Brand Mappings
- `GET /api/brand-mappings` - Get active mappings
- `POST /api/brand-mappings` - Create mapping
- `PUT /api/brand-mappings/{id}` - Update mapping
- `DELETE /api/brand-mappings/{id}` - Delete mapping

### Activity Logs
- `GET /api/activity-logs` - Get all logs

### Health Check
- `GET /health` - Server health check

## Deployment

### Deploy lên Production

1. **Chuẩn bị:**
```bash
./deploy.sh prod
```

2. **Update secret keys** trong `backend/.env.production`:
```bash
# Generate secret keys
python -c "import secrets; print(secrets.token_hex(32))"
```

3. **Deploy frontend:**
```bash
sudo mkdir -p /var/www/bill.aeseo1.org
sudo cp -r frontend/dist/* /var/www/bill.aeseo1.org/
```

4. **Start backend:**
```bash
cd backend
source venv/bin/activate
export $(cat .env.production | xargs)
gunicorn -c gunicorn_config.py "app:create_app('production')"
```

5. **Configure NGINX** - Xem [DEPLOYMENT.md](DEPLOYMENT.md)

6. **Setup SSL:**
```bash
sudo certbot --nginx -d bill.aeseo1.org
```

Xem hướng dẫn chi tiết trong [DEPLOYMENT.md](DEPLOYMENT.md)

## Troubleshooting

### Backend không start
```bash
# Check logs
python run_dev.py  # Xem error messages

# Check port conflicts
lsof -i :5004
```

### Frontend không connect với backend
- Kiểm tra `VITE_API_URL` trong `.env` file
- Kiểm tra CORS settings trong `backend/.env`
- Check browser console cho CORS errors

### CSV upload errors
- Đảm bảo CSV có đúng format
- Check column names và data types
- Xem backend logs để debug

## Features

### Upload CSV Page
- Drag & drop hoặc click to upload
- Validate CSV format
- Preview data trước khi xử lý
- Batch processing
- localStorage persistence (không mất data khi đổi tab)

### Brand Mapping Page
- CRUD operations cho brand codes
- Active/Inactive status toggle
- Statistics cards
- Search và filter

### Activity Logs Page
- Theo dõi tất cả hoạt động
- Filter by status (success/error)
- Search functionality
- Detailed error messages

## Development

### Code Style
- Frontend: ESLint + React best practices
- Backend: PEP 8 Python style guide
- Tailwind CSS cho styling

### Database Migrations
SQLite database tự động tạo tables khi start lần đầu.

### Adding New Features
1. Backend: Thêm route trong `backend/routes/`
2. Frontend: Thêm service trong `frontend/src/services/`
3. Update models nếu cần trong `backend/models/`

## Security Notes

⚠️ **QUAN TRỌNG cho Production:**

1. **Thay đổi SECRET_KEY và JWT_SECRET_KEY** trong `.env.production`
2. Sử dụng **HTTPS** cho production (Let's Encrypt)
3. Không commit `.env` files vào git (đã có trong `.gitignore`)
4. Sử dụng **Gunicorn** hoặc **uWSGI** thay vì Flask development server
5. Regular **database backups**
6. Monitor logs thường xuyên

## Contributing

Để contribute:
1. Fork repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## Support

Nếu có vấn đề:
1. Check [DEPLOYMENT.md](DEPLOYMENT.md) for setup issues
2. Check logs (backend và NGINX)
3. Verify environment variables
4. Check CORS configuration

## License

Private project - All rights reserved.

## Credits

Developed by SEO 1 Team
© 2025 - Tool Tạo Phiếu Thanh Toán
