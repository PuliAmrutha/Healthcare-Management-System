"""
Database Configuration and Connection Module
Healthcare Management System
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime
import os

# Initialize SQLAlchemy
db = SQLAlchemy()

# Initialize Migrate
migrate = Migrate()

def init_db(app):
    """
    Initialize database with Flask app
    """
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Create tables if they don't exist
    with app.app_context():
        db.create_all()
        print("✅ Database tables created/verified successfully!")

def get_db():
    """
    Get database instance
    """
    return db

def close_db(error=None):
    """
    Close database connection
    """
    db.session.remove()

def backup_database():
    """
    Create a backup of the database
    """
    try:
        import shutil
        from datetime import datetime
        
        # Create backup filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"backups/healthcare_backup_{timestamp}.db"
        
        # Create backups directory if it doesn't exist
        os.makedirs("backups", exist_ok=True)
        
        # Copy database file
        if os.path.exists("instance/healthcare.db"):
            shutil.copy2("instance/healthcare.db", backup_file)
            print(f"✅ Database backed up to {backup_file}")
            return True
        else:
            print("❌ Database file not found!")
            return False
    except Exception as e:
        print(f"❌ Backup failed: {str(e)}")
        return False

def restore_database(backup_file):
    """
    Restore database from backup
    """
    try:
        import shutil
        
        if os.path.exists(backup_file):
            shutil.copy2(backup_file, "instance/healthcare.db")
            print(f"✅ Database restored from {backup_file}")
            return True
        else:
            print("❌ Backup file not found!")
            return False
    except Exception as e:
        print(f"❌ Restore failed: {str(e)}")
        return False