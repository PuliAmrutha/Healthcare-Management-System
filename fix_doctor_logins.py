"""
Fix doctor login credentials script
Run this to create login accounts for all doctors
"""

from app import app

with app.app_context():
    from app import db, Doctor, User
    
    doctors = Doctor.query.all()
    
    if not doctors:
        print("❌ No doctors found in database")
    else:
        print(f"🔍 Found {len(doctors)} doctor(s)")
        print("=" * 50)
        
        for doctor in doctors:
            existing_user = User.query.filter_by(email=doctor.email).first()
            if not existing_user:
                new_user = User(
                    name=doctor.name,
                    email=doctor.email,
                    phone=doctor.contact,
                    role='doctor',
                    is_verified=True
                )
                new_user.set_password('doctor123')
                db.session.add(new_user)
                print(f"✅ Created: {doctor.name} - {doctor.email}")
            else:
                print(f"⏭️  Exists: {doctor.email}")
        
        db.session.commit()
        print("\n✅ All done!")