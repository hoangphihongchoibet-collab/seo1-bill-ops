#!/usr/bin/env python3
"""
Development server startup script
"""
import os
from app import create_app
from dotenv import load_dotenv

# Load development environment
load_dotenv('.env.development')

# Create Flask app with development config
app = create_app('development')

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5004))
    print(f"Starting Bill Webapp Backend - DEVELOPMENT MODE")
    print(f"Server running on http://localhost:{port}")
    print(f"API endpoints: http://localhost:{port}/api")
    app.run(host='0.0.0.0', port=port, debug=True)
