#!/usr/bin/env python3
"""
Production server startup script
"""
import os
from app import create_app
from dotenv import load_dotenv

# Load production environment
load_dotenv('.env.production')

# Create Flask app with production config
app = create_app('production')

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5004))
    print(f"Starting Bill Webapp Backend - PRODUCTION MODE")
    print(f"Server running on http://0.0.0.0:{port}")
    print(f"API endpoints available at /api")
    print("WARNING: Do not use Flask development server in production!")
    print("Consider using Gunicorn or uWSGI for production deployment.")
    app.run(host='0.0.0.0', port=port, debug=False)
