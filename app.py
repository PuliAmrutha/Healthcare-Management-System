"""
Healthcare Management System
Complete Flask Application with all modules integrated
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta
from werkzeug.utils import secure_filename
import os
import json
import random
import string

# ===== FIRST: Create Flask app =====
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthcare.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ===== FILE UPLOAD CONFIGURATION =====
UPLOAD_FOLDER = 'static/uploads/prescriptions'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx', 'txt'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Add current datetime to templates
app.jinja_env.globals.update(now=datetime.now)

# ===== SECOND: Initialize extensions =====
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Try to import Flask-Migrate, but don't fail if not installed
try:
    from flask_migrate import Migrate
    migrate = Migrate(app, db)
    print("✅ Flask-Migrate initialized")
except ImportError:
    print("⚠️ Flask-Migrate not installed, migrations disabled")

# ===== THIRD: Define Models =====
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='patient')
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    profile_picture = db.Column(db.String(200))
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Patient(db.Model):
    __tablename__ = 'patients'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, default=0)
    gender = db.Column(db.String(10), default='Not Specified')
    address = db.Column(db.Text, default='')
    phone = db.Column(db.String(20))
    medical_history = db.Column(db.Text, default='')
    blood_group = db.Column(db.String(5), default='')
    emergency_contact = db.Column(db.String(20), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='patient_profile')

class Doctor(db.Model):
    __tablename__ = 'doctors'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), default='General Physician')
    qualification = db.Column(db.String(200), default='MBBS')
    experience_years = db.Column(db.Integer, default=0)
    contact = db.Column(db.String(20))
    email = db.Column(db.String(100))
    available_days = db.Column(db.String(200), default='Mon,Tue,Wed,Thu,Fri')
    available_time_start = db.Column(db.String(10), default='09:00 AM')
    available_time_end = db.Column(db.String(10), default='05:00 PM')
    consultation_fee = db.Column(db.Float, default=500.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='doctor_profile')

class Appointment(db.Model):
    __tablename__ = 'appointments'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'))
    appointment_date = db.Column(db.Date, nullable=False)
    appointment_time = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(20), default='scheduled')
    symptoms = db.Column(db.Text, default='')
    diagnosis = db.Column(db.Text, default='')
    notes = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('Patient', backref='appointments')
    doctor = db.relationship('Doctor', backref='appointments')

class Prescription(db.Model):
    __tablename__ = 'prescriptions'
    id = db.Column(db.Integer, primary_key=True)
    prescription_number = db.Column(db.String(50), unique=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'))
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'))
    
    # Medicine Details
    medicine_name = db.Column(db.String(200), nullable=False)
    medicine_type = db.Column(db.String(50))
    dosage = db.Column(db.String(100))
    frequency = db.Column(db.String(100))
    duration = db.Column(db.String(100))
    timing = db.Column(db.String(100))
    route = db.Column(db.String(50))
    quantity = db.Column(db.Integer, default=1)
    refill_count = db.Column(db.Integer, default=0)
    
    # Instructions and Description
    description = db.Column(db.Text)
    instructions = db.Column(db.Text)
    
    # File Upload Fields
    prescription_file = db.Column(db.String(500))
    file_name = db.Column(db.String(200))
    file_size = db.Column(db.Integer)
    file_type = db.Column(db.String(50))
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    dispensed = db.Column(db.Boolean, default=False)
    dispensed_date = db.Column(db.DateTime)
    dispensed_by = db.Column(db.String(100))
    
    # Timestamps
    prescribed_date = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = db.relationship('Patient', backref='prescriptions')
    doctor = db.relationship('Doctor', backref='prescriptions')
    appointment = db.relationship('Appointment', backref='prescriptions')
    
    def generate_prescription_number(self):
        """Generate unique prescription number"""
        prefix = 'RX'
        timestamp = datetime.now().strftime('%Y%m%d')
        random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        return f"{prefix}{timestamp}{random_chars}"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.prescription_number:
            self.prescription_number = self.generate_prescription_number()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create tables
with app.app_context():
    db.create_all()
    print("✅ Database tables created!")

# ===== HELPER FUNCTIONS =====
def get_role_dashboard_url():
    """Get the appropriate dashboard URL based on user role"""
    if current_user.role == 'doctor':
        return url_for('doctor_dashboard')
    elif current_user.role == 'patient':
        return url_for('dashboard')
    else:
        return url_for('dashboard')

# ===== FOURTH: ALL ROUTES GO HERE =====

# 1️⃣ Registration Module
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        role = request.form.get('role', 'patient')
        
        # Check if user exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered!', 'danger')
            return redirect(url_for('register'))
        
        # Create new user
        new_user = User(name=name, email=email, phone=phone, role=role, is_verified=True)
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.flush()
        
        # Create role-specific profile
        if role == 'patient':
            patient = Patient(
                user_id=new_user.id,
                name=name,
                phone=phone
            )
            db.session.add(patient)
            flash('Patient registration successful!', 'success')
            
        elif role == 'doctor':
            doctor = Doctor(
                user_id=new_user.id,
                name=name,
                contact=phone,
                email=email
            )
            db.session.add(doctor)
            flash('Doctor registration successful!', 'success')
            
        elif role == 'staff':
            flash('Staff registration successful!', 'success')
        
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

# 2️⃣ Login Module
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            user.last_login = datetime.utcnow()
            db.session.commit()
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['user_role'] = user.role
            flash('Login successful!', 'success')
            return redirect(get_role_dashboard_url())
        else:
            flash('Invalid email or password!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# 3️⃣ Patient Management Module
@app.route('/patients')
@login_required
def patients():
    if current_user.role in ['doctor', 'staff', 'admin']:
        all_patients = Patient.query.all()
    else:
        all_patients = Patient.query.filter_by(user_id=current_user.id).all()
    return render_template('patients.html', patients=all_patients)

@app.route('/add_patient', methods=['GET', 'POST'])
@login_required
def add_patient():
    if current_user.role not in ['staff', 'admin']:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        name = request.form['name']
        age = request.form.get('age', 0)
        gender = request.form.get('gender', 'Not Specified')
        address = request.form.get('address', '')
        phone = request.form['phone']
        medical_history = request.form.get('medical_history', '')
        blood_group = request.form.get('blood_group', '')
        emergency_contact = request.form.get('emergency_contact', '')
        
        new_patient = Patient(
            name=name,
            age=age,
            gender=gender,
            address=address,
            phone=phone,
            medical_history=medical_history,
            blood_group=blood_group,
            emergency_contact=emergency_contact
        )
        
        db.session.add(new_patient)
        db.session.commit()
        
        flash('Patient added successfully!', 'success')
        return redirect(url_for('patients'))
    
    return render_template('add_patient.html')

@app.route('/patient/<int:id>')
@login_required
def view_patient(id):
    patient = Patient.query.get_or_404(id)
    appointments = Appointment.query.filter_by(patient_id=id).order_by(Appointment.appointment_date.desc()).all()
    prescriptions = Prescription.query.filter_by(patient_id=id).order_by(Prescription.prescribed_date.desc()).all()
    return render_template('view_patient.html', patient=patient, appointments=appointments, prescriptions=prescriptions)

@app.route('/patient/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_patient(id):
    patient = Patient.query.get_or_404(id)
    if current_user.role not in ['staff', 'admin'] and current_user.id != patient.user_id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        patient.name = request.form['name']
        patient.age = request.form.get('age', 0)
        patient.gender = request.form.get('gender', 'Not Specified')
        patient.address = request.form.get('address', '')
        patient.phone = request.form['phone']
        patient.medical_history = request.form.get('medical_history', '')
        patient.blood_group = request.form.get('blood_group', '')
        patient.emergency_contact = request.form.get('emergency_contact', '')
        
        db.session.commit()
        flash('Patient updated successfully!', 'success')
        return redirect(url_for('patients'))
    
    return render_template('edit_patient.html', patient=patient)

# 4️⃣ Doctor Management Module
@app.route('/doctors')
@login_required
def doctors():
    all_doctors = Doctor.query.all()
    return render_template('doctors.html', doctors=all_doctors)

@app.route('/add_doctor', methods=['GET', 'POST'])
@login_required
def add_doctor():
    if current_user.role not in ['staff', 'admin']:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        name = request.form['name']
        specialization = request.form.get('specialization', 'General Physician')
        qualification = request.form.get('qualification', 'MBBS')
        experience_years = request.form.get('experience_years', 0)
        contact = request.form['contact']
        email = request.form['email']
        available_days = request.form.get('available_days', 'Mon,Tue,Wed,Thu,Fri')
        available_time_start = request.form.get('available_time_start', '09:00 AM')
        available_time_end = request.form.get('available_time_end', '05:00 PM')
        consultation_fee = request.form.get('consultation_fee', 500)
        
        new_doctor = Doctor(
            name=name,
            specialization=specialization,
            qualification=qualification,
            experience_years=int(experience_years),
            contact=contact,
            email=email,
            available_days=available_days,
            available_time_start=available_time_start,
            available_time_end=available_time_end,
            consultation_fee=float(consultation_fee)
        )
        
        db.session.add(new_doctor)
        db.session.commit()
        
        flash('Doctor added successfully!', 'success')
        return redirect(url_for('doctors'))
    
    return render_template('add_doctor.html')

@app.route('/doctor/<int:id>')
@login_required
def view_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    appointments = Appointment.query.filter_by(doctor_id=id).order_by(Appointment.appointment_date.desc()).all()
    return render_template('view_doctor.html', doctor=doctor, appointments=appointments)

# 5️⃣ Appointment Module
@app.route('/appointments')
@login_required
def appointments():
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if patient:
            user_appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.appointment_date.desc()).all()
        else:
            user_appointments = []
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if doctor:
            user_appointments = Appointment.query.filter_by(doctor_id=doctor.id).order_by(Appointment.appointment_date.desc()).all()
        else:
            user_appointments = []
    else:
        user_appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
    
    return render_template('appointments.html', appointments=user_appointments)

@app.route('/book_appointment', methods=['GET', 'POST'])
@login_required
def book_appointment():
    if current_user.role != 'patient':
        flash('Only patients can book appointments!', 'danger')
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        doctor_id = request.form['doctor_id']
        appointment_date = datetime.strptime(request.form['appointment_date'], '%Y-%m-%d').date()
        appointment_time = request.form['appointment_time']
        symptoms = request.form['symptoms']
        
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient:
            patient = Patient(
                user_id=current_user.id,
                name=current_user.name,
                phone=current_user.phone
            )
            db.session.add(patient)
            db.session.commit()
        
        # Check if slot is available
        existing = Appointment.query.filter_by(
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            status='scheduled'
        ).first()
        
        if existing:
            flash('This time slot is already booked!', 'danger')
            return redirect(url_for('book_appointment'))
        
        new_appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            symptoms=symptoms,
            status='scheduled'
        )
        
        db.session.add(new_appointment)
        db.session.commit()
        
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('appointments'))
    
    doctors = Doctor.query.all()
    return render_template('book_appointment.html', doctors=doctors)

@app.route('/appointment/cancel/<int:id>')
@login_required
def cancel_appointment(id):
    appointment = Appointment.query.get_or_404(id)
    
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient or appointment.patient_id != patient.id:
            flash('Unauthorized!', 'danger')
            return redirect(url_for('appointments'))
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if not doctor or appointment.doctor_id != doctor.id:
            flash('Unauthorized!', 'danger')
            return redirect(url_for('appointments'))
    
    appointment.status = 'cancelled'
    db.session.commit()
    flash('Appointment cancelled!', 'info')
    return redirect(url_for('appointments'))

# ===== PRESCRIPTION ROUTES =====

# Main Prescriptions Listing Page
@app.route('/prescriptions')
@login_required
def prescriptions():
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if patient:
            all_prescriptions = Prescription.query.filter_by(patient_id=patient.id)\
                .order_by(Prescription.prescribed_date.desc()).all()
        else:
            all_prescriptions = []
            
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if doctor:
            all_prescriptions = Prescription.query.filter_by(doctor_id=doctor.id)\
                .order_by(Prescription.prescribed_date.desc()).all()
        else:
            all_prescriptions = []
            
    else:  # staff or admin
        all_prescriptions = Prescription.query\
            .order_by(Prescription.prescribed_date.desc()).all()
    
    return render_template('prescriptions.html', prescriptions=all_prescriptions)

# ===== DOCTOR PRESCRIPTION UPLOAD ROUTES =====

# Doctor's Dashboard
@app.route('/doctor/dashboard')
@login_required
def doctor_dashboard():
    if current_user.role != 'doctor':
        flash('Access denied!', 'danger')
        return redirect(url_for('dashboard'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        flash('Doctor profile not found!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Get today's appointments
    today = datetime.now().date()
    today_appointments = Appointment.query.filter_by(
        doctor_id=doctor.id,
        appointment_date=today,
        status='scheduled'
    ).all()
    
    # Get upcoming appointments
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date >= today,
        Appointment.status == 'scheduled'
    ).order_by(Appointment.appointment_date).limit(10).all()
    
    # Get completed appointments
    completed_appointments = Appointment.query.filter_by(
        doctor_id=doctor.id,
        status='completed'
    ).order_by(Appointment.appointment_date.desc()).limit(10).all()
    
    # Statistics
    total_patients = db.session.query(Appointment.patient_id).filter_by(doctor_id=doctor.id).distinct().count()
    total_appointments = Appointment.query.filter_by(doctor_id=doctor.id).count()
    completed_count = Appointment.query.filter_by(doctor_id=doctor.id, status='completed').count()
    pending_count = Appointment.query.filter_by(doctor_id=doctor.id, status='scheduled').count()
    
    # Recent prescriptions
    recent_prescriptions = Prescription.query.filter_by(doctor_id=doctor.id)\
        .order_by(Prescription.prescribed_date.desc()).limit(5).all()
    
    return render_template('doctor_dashboard.html',
                         doctor=doctor,
                         today_appointments=today_appointments,
                         upcoming_appointments=upcoming_appointments,
                         completed_appointments=completed_appointments,
                         recent_prescriptions=recent_prescriptions,
                         total_patients=total_patients,
                         total_appointments=total_appointments,
                         completed_count=completed_count,
                         pending_count=pending_count)

# Doctor's Appointment List
@app.route('/doctor/appointments')
@login_required
def doctor_appointments():
    if current_user.role != 'doctor':
        flash('Access denied!', 'danger')
        return redirect(url_for('dashboard'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        flash('Doctor profile not found!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Get all appointments for this doctor
    all_appointments = Appointment.query.filter_by(doctor_id=doctor.id)\
        .order_by(Appointment.appointment_date.desc()).all()
    
    return render_template('doctor_appointments.html', 
                         appointments=all_appointments,
                         doctor=doctor)

# Enhanced Upload Prescription Form with File Upload
@app.route('/doctor/upload_prescription/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
def upload_prescription(appointment_id):
    if current_user.role != 'doctor':
        flash('Access denied!', 'danger')
        return redirect(url_for('dashboard'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not doctor:
        flash('Doctor profile not found!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Verify this appointment belongs to this doctor
    if appointment.doctor_id != doctor.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('doctor_appointments'))
    
    if request.method == 'POST':
        # Get form data
        medicine_name = request.form.get('medicine_name')
        medicine_type = request.form.get('medicine_type')
        dosage = request.form.get('dosage')
        frequency = request.form.get('frequency')
        duration = request.form.get('duration')
        timing = request.form.get('timing')
        route = request.form.get('route')
        quantity = request.form.get('quantity', 1)
        refill = request.form.get('refill', 0)
        instructions = request.form.get('instructions')
        description = request.form.get('description')
        diagnosis = request.form.get('diagnosis')
        notes = request.form.get('notes')
        
        # Handle file upload
        file = request.files.get('prescription_file')
        file_path = None
        file_name = None
        file_size = None
        file_type = None
        
        if file and file.filename and allowed_file(file.filename):
            # Secure the filename
            filename = secure_filename(file.filename)
            
            # Create unique filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            unique_filename = f"RX_{appointment_id}_{timestamp}_{filename}"
            
            # Save file
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(file_path)
            
            # Get file details
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)
            file_name = filename
            file_type = file.content_type
            
            # Store relative path in database
            file_path = f"uploads/prescriptions/{unique_filename}"
            
            flash('File uploaded successfully!', 'success')
        elif file and file.filename:
            flash('Invalid file type. Allowed types: png, jpg, jpeg, gif, pdf, doc, docx, txt', 'danger')
            return redirect(request.url)
        
        # Create new prescription with all fields
        new_prescription = Prescription(
            patient_id=appointment.patient_id,
            doctor_id=doctor.id,
            appointment_id=appointment_id,
            medicine_name=medicine_name,
            medicine_type=medicine_type,
            dosage=dosage,
            frequency=frequency,
            duration=duration,
            timing=timing,
            route=route,
            quantity=int(quantity) if quantity else 1,
            refill_count=int(refill) if refill else 0,
            instructions=instructions,
            description=description,
            prescription_file=file_path,
            file_name=file_name,
            file_size=file_size,
            file_type=file_type,
            prescribed_date=datetime.utcnow()
        )
        
        db.session.add(new_prescription)
        
        # Update appointment with diagnosis
        appointment.diagnosis = diagnosis
        appointment.notes = notes
        appointment.status = 'completed'
        db.session.commit()
        
        flash('✅ Prescription uploaded successfully!', 'success')
        
        return redirect(url_for('prescription_success', prescription_id=new_prescription.id))
    
    return render_template('upload_prescription.html', appointment=appointment, doctor=doctor)

# Prescription Success Page
@app.route('/prescription/success/<int:prescription_id>')
@login_required
def prescription_success(prescription_id):
    prescription = Prescription.query.get_or_404(prescription_id)
    return render_template('prescription_success.html', prescription=prescription)

# View Single Prescription
@app.route('/prescription/view/<int:prescription_id>')
@login_required
def view_prescription(prescription_id):
    prescription = Prescription.query.get_or_404(prescription_id)
    
    # Check authorization
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient or prescription.patient_id != patient.id:
            flash('Unauthorized access!', 'danger')
            return redirect(url_for('dashboard'))
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if not doctor or prescription.doctor_id != doctor.id:
            flash('Unauthorized access!', 'danger')
            return redirect(url_for('dashboard'))
    
    return render_template('view_prescription.html', prescription=prescription)

# Get Prescription Details for Modal
@app.route('/get_prescription/<int:prescription_id>')
@login_required
def get_prescription(prescription_id):
    prescription = Prescription.query.get_or_404(prescription_id)
    
    # Check authorization
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient or prescription.patient_id != patient.id:
            return 'Unauthorized', 403
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if not doctor or prescription.doctor_id != doctor.id:
            return 'Unauthorized', 403
    
    return render_template('prescription_preview.html', prescription=prescription)

# Download Prescription as PDF
@app.route('/prescription/download/<int:prescription_id>')
@login_required
def download_prescription(prescription_id):
    prescription = Prescription.query.get_or_404(prescription_id)
    
    # Check authorization
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient or prescription.patient_id != patient.id:
            flash('Unauthorized access!', 'danger')
            return redirect(url_for('dashboard'))
    
    # Generate PDF
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.lib.enums import TA_CENTER
        from io import BytesIO
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        styles = getSampleStyleSheet()
        elements = []
        
        # Hospital Header
        header_style = ParagraphStyle(
            'CustomHeader',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_CENTER,
            spaceAfter=6
        )
        elements.append(Paragraph("Healthcare Management System", header_style))
        
        sub_style = ParagraphStyle(
            'SubHeader',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#7f8c8d'),
            alignment=TA_CENTER,
            spaceAfter=20
        )
        elements.append(Paragraph("123 Medical Street, Healthcare City", sub_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Prescription Title with Number
        title_style = ParagraphStyle(
            'Title',
            parent=styles['Heading2'],
            fontSize=18,
            textColor=colors.HexColor('#27ae60'),
            alignment=TA_CENTER,
            spaceAfter=20
        )
        elements.append(Paragraph(f"MEDICAL PRESCRIPTION #{prescription.prescription_number}", title_style))
        
        # Doctor and Patient Info
        data = [
            ['Doctor Information', 'Patient Information'],
            [f'Dr. {prescription.doctor.name}', f'{prescription.patient.name}'],
            [f'Specialization: {prescription.doctor.specialization}', f'Age: {prescription.patient.age} years'],
            [f'License: {prescription.doctor.qualification}', f'Gender: {prescription.patient.gender}'],
            [f'Date: {prescription.prescribed_date.strftime("%d-%m-%Y")}', f'Patient ID: PAT{prescription.patient.id:04d}'],
        ]
        
        table = Table(data, colWidths=[3*inch, 3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Prescription Details
        rx_data = [
            ['Medicine', 'Dosage', 'Frequency', 'Duration'],
            [prescription.medicine_name, prescription.dosage, prescription.frequency, prescription.duration],
        ]
        
        rx_table = Table(rx_data, colWidths=[2*inch, 1.2*inch, 1.5*inch, 1.2*inch])
        rx_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(rx_table)
        elements.append(Spacer(1, 0.2*inch))
        
        # Instructions
        if prescription.instructions:
            elements.append(Paragraph(f"<b>Instructions:</b> {prescription.instructions}", styles['Normal']))
            elements.append(Spacer(1, 0.2*inch))
        
        # Description
        if prescription.description:
            elements.append(Paragraph(f"<b>Description:</b> {prescription.description}", styles['Normal']))
            elements.append(Spacer(1, 0.2*inch))
        
        elements.append(Spacer(1, 0.5*inch))
        
        # Signature
        sig_data = [
            ['Doctor\'s Signature', 'Date'],
            [f'Dr. {prescription.doctor.name}', prescription.prescribed_date.strftime('%d-%m-%Y')],
        ]
        
        sig_table = Table(sig_data, colWidths=[3*inch, 3*inch])
        sig_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 20),
            ('TOPPADDING', (0, 1), (-1, -1), 20),
        ]))
        elements.append(sig_table)
        
        # Footer Note
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.gray,
            alignment=TA_CENTER
        )
        elements.append(Spacer(1, 0.3*inch))
        elements.append(Paragraph("This is a computer generated prescription. Valid with doctor's signature.", footer_style))
        
        doc.build(elements)
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f'prescription_{prescription.prescription_number}.pdf',
            mimetype='application/pdf'
        )
    except ImportError:
        flash('PDF generation library not installed. Install reportlab: pip install reportlab', 'warning')
        return redirect(url_for('view_prescription', prescription_id=prescription_id))

# Print Prescription
@app.route('/prescription/print/<int:prescription_id>')
@login_required
def print_prescription(prescription_id):
    prescription = Prescription.query.get_or_404(prescription_id)
    
    # Check authorization
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient or prescription.patient_id != patient.id:
            flash('Unauthorized access!', 'danger')
            return redirect(url_for('dashboard'))
    
    return render_template('print_prescription.html', prescription=prescription)

# API endpoint for medicine suggestions
@app.route('/api/medicines')
@login_required
def api_medicines():
    search = request.args.get('q', '')
    common_medicines = [
        'Paracetamol', 'Amoxicillin', 'Azithromycin', 'Cetirizine', 'Ibuprofen',
        'Metformin', 'Amlodipine', 'Omeprazole', 'Dolo 650', 'Crocin',
        'Diclofenac', 'Losartan', 'Atorvastatin', 'Metronidazole', 'Ciprofloxacin'
    ]
    suggestions = [m for m in common_medicines if search.lower() in m.lower()]
    return jsonify(suggestions[:10])

# 7️⃣ Dashboard Module
@app.route('/')
@app.route('/dashboard')
@login_required
def dashboard():
    patient_count = Patient.query.count()
    doctor_count = Doctor.query.count()
    
    appointment_count = 0
    prescription_count = 0
    recent_appointments = []
    recent_prescriptions = []
    
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if patient:
            appointment_count = Appointment.query.filter_by(patient_id=patient.id).count()
            prescription_count = Prescription.query.filter_by(patient_id=patient.id).count()
            recent_appointments = Appointment.query.filter_by(patient_id=patient.id)\
                .order_by(Appointment.appointment_date.desc())\
                .limit(5).all()
            recent_prescriptions = Prescription.query.filter_by(patient_id=patient.id)\
                .order_by(Prescription.prescribed_date.desc())\
                .limit(5).all()
            
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if doctor:
            appointment_count = Appointment.query.filter_by(doctor_id=doctor.id).count()
            prescription_count = Prescription.query.filter_by(doctor_id=doctor.id).count()
            recent_appointments = Appointment.query.filter_by(doctor_id=doctor.id)\
                .order_by(Appointment.appointment_date.desc())\
                .limit(5).all()
            recent_prescriptions = Prescription.query.filter_by(doctor_id=doctor.id)\
                .order_by(Prescription.prescribed_date.desc())\
                .limit(5).all()
        else:
            # Create doctor profile if missing
            doctor = Doctor(
                user_id=current_user.id,
                name=current_user.name,
                contact=current_user.phone,
                email=current_user.email
            )
            db.session.add(doctor)
            db.session.commit()
            flash('Doctor profile created!', 'info')
            
    else:
        appointment_count = Appointment.query.count()
        prescription_count = Prescription.query.count()
        recent_appointments = Appointment.query\
            .order_by(Appointment.appointment_date.desc())\
            .limit(5).all()
        recent_prescriptions = Prescription.query\
            .order_by(Prescription.prescribed_date.desc())\
            .limit(5).all()
    
    return render_template('dashboard.html',
                         patient_count=patient_count,
                         doctor_count=doctor_count,
                         appointment_count=appointment_count,
                         prescription_count=prescription_count,
                         recent_appointments=recent_appointments,
                         recent_prescriptions=recent_prescriptions)

# ===== CREATE SAMPLE DATA =====
@app.route('/create_sample_data')
def create_sample_data():
    try:
        # Check if admin exists
        admin = User.query.filter_by(email='admin@hospital.com').first()
        if not admin:
            admin = User(
                name='Admin User',
                email='admin@hospital.com',
                phone='1234567890',
                role='admin',
                is_verified=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            # Create sample doctors
            doctors = [
                {
                    'name': 'Dr. John Smith',
                    'specialization': 'Cardiologist',
                    'qualification': 'MD, DM',
                    'experience_years': 15,
                    'contact': '1111111111',
                    'email': 'john.smith@hospital.com'
                },
                {
                    'name': 'Dr. Sarah Johnson',
                    'specialization': 'Neurologist',
                    'qualification': 'MD, DM',
                    'experience_years': 12,
                    'contact': '2222222222',
                    'email': 'sarah.johnson@hospital.com'
                },
                {
                    'name': 'Dr. Michael Lee',
                    'specialization': 'Pediatrician',
                    'qualification': 'MD',
                    'experience_years': 8,
                    'contact': '3333333333',
                    'email': 'michael.lee@hospital.com'
                }
            ]
            
            for doc_data in doctors:
                # Create user for doctor
                doc_user = User(
                    name=doc_data['name'],
                    email=doc_data['email'],
                    phone=doc_data['contact'],
                    role='doctor',
                    is_verified=True
                )
                doc_user.set_password('doctor123')
                db.session.add(doc_user)
                db.session.flush()
                
                # Create doctor profile
                doctor = Doctor(
                    user_id=doc_user.id,
                    name=doc_data['name'],
                    specialization=doc_data['specialization'],
                    qualification=doc_data['qualification'],
                    experience_years=doc_data['experience_years'],
                    contact=doc_data['contact'],
                    email=doc_data['email']
                )
                db.session.add(doctor)
            
            # Create sample patient
            patient_user = User(
                name='Patient Demo',
                email='patient@hospital.com',
                phone='9999999999',
                role='patient',
                is_verified=True
            )
            patient_user.set_password('patient123')
            db.session.add(patient_user)
            db.session.flush()
            
            patient = Patient(
                user_id=patient_user.id,
                name='Patient Demo',
                age=30,
                gender='Male',
                phone='9999999999',
                blood_group='O+'
            )
            db.session.add(patient)
            
            db.session.commit()
            return "✅ Sample data created successfully!"
        else:
            return "✅ Sample data already exists!"
    except Exception as e:
        return f"❌ Error creating sample data: {str(e)}"

# ===== LAST: Run the app =====
if __name__ == '__main__':
    app.run(debug=True)