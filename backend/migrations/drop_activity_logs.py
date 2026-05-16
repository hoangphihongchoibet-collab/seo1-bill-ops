"""
Migration: Drop the activity_logs table (feature removed).

Usage:
    cd backend
    source venv/bin/activate
    PYTHONPATH=. python migrations/drop_activity_logs.py
"""
from sqlalchemy import text, inspect

from database.db import db
from app import create_app


def run_migration():
    app = create_app()
    with app.app_context():
        if 'activity_logs' not in inspect(db.engine).get_table_names():
            print("✅ Table activity_logs does not exist. Nothing to drop.")
            return

        db.session.execute(text('DROP TABLE activity_logs'))
        db.session.commit()
        print("✅ Dropped table activity_logs.")


if __name__ == '__main__':
    run_migration()
