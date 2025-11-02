"""
Database setup and initialization
"""
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

# Initialize extensions
db = SQLAlchemy()
jwt = JWTManager()

def init_db(app):
    """Initialize database with app"""
    db.init_app(app)
    jwt.init_app(app)
    
    with app.app_context():
        # Import models to register them
        from models import user, brand_mapping, invoice, invoice_group, invoice_item, activity_log
        
        # Create all tables
        db.create_all()
        
        # Create default admin user if not exists
        from models.user import User
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@billwebapp.com',
                full_name='Administrator',
                role='admin'
            )
            admin.set_password('admin123')  # Change this in production!
            db.session.add(admin)
            db.session.commit()
            print("✅ Default admin user created (username: admin, password: admin123)")
        
        # Create default brand mappings if not exists
        from models.brand_mapping import BrandMapping
        if BrandMapping.query.count() == 0:
            default_mappings = [
                ('NS', 'Brands-Martech-S'),
                ('DTS', 'Pub-S-Đè-F'),
                ('MAX88', 'BC159109'),
                ('FM88', 'BC115872'),
                ('SOC88', 'BC170698'),
                ('NET88', 'AC183423'),
                ('MANCLUB', 'BC118109'),
                ('IWIN', 'BC115105'),
                ('SUNWIN', 'BC123115'),
                ('HITCLUB', 'BC114103'),
                ('GO88', 'BC114102'),
                ('LEO88', 'AC112172'),
                ('789CLUB', 'BC125055'),
                ('B52CLUB', 'BC114098'),
                ('NHATVIP', 'BC124110'),
                ('RIKVIP', 'BC115114'),
                ('GEMWIN', 'BC126594'),
                ('DV88', 'BC139676'),
                ('RIKBET', 'BC226728'),
                ('GEM88', 'BC139677'),
                ('MAYCLUB', 'BC127109'),
            ]
            
            for code, name in default_mappings:
                mapping = BrandMapping(
                    classification_code=code,
                    group_name=name,
                    is_active=True,
                    created_by_user_id=admin.id
                )
                db.session.add(mapping)
            
            db.session.commit()
            print(f"✅ Created {len(default_mappings)} default brand mappings")