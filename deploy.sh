#!/bin/bash

# Bill Webapp Deployment Script
# Usage: ./deploy.sh [dev|prod]

set -e  # Exit on error

MODE=${1:-dev}
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "======================================"
echo "Bill Webapp Deployment Script"
echo "Mode: $MODE"
echo "======================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check if mode is valid
if [[ "$MODE" != "dev" && "$MODE" != "prod" ]]; then
    print_error "Invalid mode: $MODE"
    echo "Usage: ./deploy.sh [dev|prod]"
    exit 1
fi

# Frontend Build
echo "1. Building Frontend..."
cd "$PROJECT_ROOT/frontend"

if [ ! -d "node_modules" ]; then
    print_warning "Installing frontend dependencies..."
    npm install
fi

if [ "$MODE" == "prod" ]; then
    npm run build
    print_success "Frontend built for production"
else
    npm run build:dev
    print_success "Frontend built for development"
fi

echo ""

# Backend Setup
echo "2. Setting up Backend..."
cd "$PROJECT_ROOT/backend"

if [ ! -d "venv" ]; then
    print_warning "Creating virtual environment..."
    python3 -m venv venv
fi

print_warning "Activating virtual environment..."
source venv/bin/activate

print_warning "Installing backend dependencies..."
pip install -q -r requirements.txt

if [ "$MODE" == "prod" ]; then
    # Check if production .env exists and has proper secret keys
    if [ -f ".env.production" ]; then
        if grep -q "your-production-secret-key-here-change-me" .env.production || \
           grep -q "your-production-jwt-secret-key-here-change-me" .env.production; then
            print_error "SECURITY WARNING!"
            echo "Please update SECRET_KEY and JWT_SECRET_KEY in backend/.env.production"
            echo "Generate secure keys with: python -c \"import secrets; print(secrets.token_hex(32))\""
            echo ""
            read -p "Continue anyway? (not recommended) [y/N]: " -n 1 -r
            echo
            if [[ ! $REPLY =~ ^[Yy]$ ]]; then
                exit 1
            fi
        fi
    else
        print_error ".env.production not found!"
        exit 1
    fi

    # Check if gunicorn is installed
    if ! pip show gunicorn > /dev/null 2>&1; then
        print_warning "Installing gunicorn for production..."
        pip install gunicorn python-dotenv
    fi

    print_success "Backend configured for production"
else
    print_success "Backend configured for development"
fi

echo ""

# Summary
echo "======================================"
echo "Deployment Summary"
echo "======================================"
echo "Mode: $MODE"
echo "Frontend build: $PROJECT_ROOT/frontend/dist"
echo ""

if [ "$MODE" == "prod" ]; then
    echo "Next steps for PRODUCTION deployment:"
    echo ""
    echo "1. Copy frontend to web root:"
    echo "   sudo mkdir -p /var/www/bill.aeseo1.org"
    echo "   sudo cp -r $PROJECT_ROOT/frontend/dist/* /var/www/bill.aeseo1.org/"
    echo ""
    echo "2. Start backend with Gunicorn:"
    echo "   cd $PROJECT_ROOT/backend"
    echo "   source venv/bin/activate"
    echo "   export \$(cat .env.production | xargs)"
    echo "   gunicorn -c gunicorn_config.py \"app:create_app('production')\""
    echo ""
    echo "3. Or use systemd service (see DEPLOYMENT.md)"
    echo ""
    echo "4. Configure NGINX (see DEPLOYMENT.md)"
    echo ""
    echo "5. Setup SSL with Let's Encrypt:"
    echo "   sudo certbot --nginx -d bill.aeseo1.org"
    echo ""
    print_warning "See DEPLOYMENT.md for detailed instructions"
else
    echo "Starting DEVELOPMENT servers:"
    echo ""
    echo "1. Backend (Terminal 1):"
    echo "   cd $PROJECT_ROOT/backend"
    echo "   source venv/bin/activate"
    echo "   python run_dev.py"
    echo ""
    echo "2. Frontend (Terminal 2):"
    echo "   cd $PROJECT_ROOT/frontend"
    echo "   npm run dev"
    echo ""
    echo "Access: http://localhost:5173"
fi

echo ""
print_success "Deployment preparation complete!"
