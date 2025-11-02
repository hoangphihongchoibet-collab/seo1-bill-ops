"""
Main Flask Application
"""
from flask import Flask, jsonify
from flask_cors import CORS
from config import config
from database.db import init_db

def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)
    
    # Load config
    app.config.from_object(config[config_name])
    
    # Initialize CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": app.config['CORS_ORIGINS'],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Initialize database
    init_db(app)

    # Configure JWT error handlers
    from database.db import jwt

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'error': 'Token đã hết hạn. Vui lòng đăng nhập lại.'
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            'error': 'Token không hợp lệ. Vui lòng đăng nhập lại.'
        }), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({
            'error': 'Yêu cầu token xác thực. Vui lòng đăng nhập.'
        }), 401

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'error': 'Token đã bị thu hồi. Vui lòng đăng nhập lại.'
        }), 401

    # Register blueprints
    from routes.brand_mapping import mapping_bp
    from routes.upload import upload_bp
    from routes.invoice import invoice_bp
    from routes.activity_log import activity_log_bp

    app.register_blueprint(mapping_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(invoice_bp)
    app.register_blueprint(activity_log_bp)
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return jsonify({'status': 'healthy'}), 200
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5004, debug=True)