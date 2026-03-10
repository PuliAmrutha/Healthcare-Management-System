"""
Database Models Module
Healthcare Management System
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
from database import db
import json

# ========================================
# USER MANAGEMENT MODELS
# ========================================

class User(UserMixin, db.Model):
    """
    User Model - Handles authentication and basic user info
    Module 1 & 2: Registration and Login
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    phone = db.Column(db.String(20))
    role = db.Column(db.String(20), default='patient')  # patient, doctor, admin, staff
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    profile_picture = db.Column(db.String(200))
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient_profile = db.relationship('Patient', backref='user', uselist=False, cascade='all, delete-orphan')
    doctor_profile = db.relationship('Doctor', backref='user', uselist=False, cascade='all, delete-orphan')
    staff_profile = db.relationship('Staff', backref='user', uselist=False, cascade='all, delete-orphan')
    activity_logs = db.relationship('ActivityLog', backref='user', lazy='dynamic')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        """Get user's full name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    def to_dict(self):
        """Convert user object to dictionary"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'role': self.role,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def __repr__(self):
        return f'<User {self.username}>'


# ========================================
# PATIENT MANAGEMENT MODELS
# ========================================

class Patient(db.Model):
    """
    Patient Model - Stores detailed patient information
    Module 3: Patient Management
    """
    __tablename__ = 'patients'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    
    # Personal Information
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    date_of_birth = db.Column(db.Date)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    blood_group = db.Column(db.String(5))
    marital_status = db.Column(db.String(20))
    occupation = db.Column(db.String(100))
    
    # Contact Information
    phone = db.Column(db.String(20))
    alternate_phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address_line1 = db.Column(db.String(200))
    address_line2 = db.Column(db.String(200))
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    zip_code = db.Column(db.String(20))
    country = db.Column(db.String(100), default='India')
    
    # Emergency Contact
    emergency_contact_name = db.Column(db.String(100))
    emergency_contact_relation = db.Column(db.String(50))
    emergency_contact_phone = db.Column(db.String(20))
    
    # Medical Information
    medical_history = db.Column(db.Text)
    allergies = db.Column(db.Text)
    chronic_conditions = db.Column(db.Text)
    current_medications = db.Column(db.Text)
    past_surgeries = db.Column(db.Text)
    family_history = db.Column(db.Text)
    blood_pressure = db.Column(db.String(20))
    diabetes = db.Column(db.Boolean, default=False)
    height = db.Column(db.Float)  # in cm
    weight = db.Column(db.Float)  # in kg
    bmi = db.Column(db.Float)
    
    # Insurance Information
    insurance_provider = db.Column(db.String(100))
    insurance_policy_number = db.Column(db.String(50))
    insurance_expiry_date = db.Column(db.Date)
    insurance_type = db.Column(db.String(50))
    
    # Additional Information
    referred_by = db.Column(db.String(100))
    registration_date = db.Column(db.Date, default=date.today)
    registration_number = db.Column(db.String(50), unique=True)
    profile_photo = db.Column(db.String(200))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    appointments = db.relationship('Appointment', backref='patient', lazy='dynamic', cascade='all, delete-orphan')
    prescriptions = db.relationship('Prescription', backref='patient', lazy='dynamic', cascade='all, delete-orphan')
    medical_records = db.relationship('MedicalRecord', backref='patient', lazy='dynamic', cascade='all, delete-orphan')
    lab_reports = db.relationship('LabReport', backref='patient', lazy='dynamic', cascade='all, delete-orphan')
    bills = db.relationship('Bill', backref='patient', lazy='dynamic', cascade='all, delete-orphan')
    vitals = db.relationship('VitalSign', backref='patient', lazy='dynamic', cascade='all, delete-orphan')
    
    def get_full_name(self):
        """Get patient's full name"""
        return f"{self.first_name} {self.last_name}"
    
    def calculate_age(self):
        """Calculate age from date of birth"""
        if self.date_of_birth:
            today = date.today()
            age = today.year - self.date_of_birth.year
            if today.month < self.date_of_birth.month or \
               (today.month == self.date_of_birth.month and today.day < self.date_of_birth.day):
                age -= 1
            return age
        return self.age
    
    def calculate_bmi(self):
        """Calculate BMI from height and weight"""
        if self.height and self.weight and self.height > 0:
            height_m = self.height / 100  # Convert cm to m
            bmi = self.weight / (height_m * height_m)
            return round(bmi, 2)
        return None
    
    def get_bmi_category(self):
        """Get BMI category"""
        bmi = self.calculate_bmi()
        if bmi:
            if bmi < 18.5:
                return "Underweight"
            elif bmi < 25:
                return "Normal weight"
            elif bmi < 30:
                return "Overweight"
            else:
                return "Obese"
        return "Unknown"
    
    def to_dict(self):
        """Convert patient object to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'full_name': self.get_full_name(),
            'first_name': self.first_name,
            'last_name': self.last_name,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'age': self.calculate_age(),
            'gender': self.gender,
            'blood_group': self.blood_group,
            'phone': self.phone,
            'email': self.email,
            'address': f"{self.address_line1}, {self.city}, {self.state}",
            'registration_number': self.registration_number,
            'registration_date': self.registration_date.isoformat() if self.registration_date else None
        }
    
    def __repr__(self):
        return f'<Patient {self.get_full_name()}>'


# ========================================
# DOCTOR MANAGEMENT MODELS
# ========================================

class Doctor(db.Model):
    """
    Doctor Model - Stores doctor information
    Module 4: Doctor Management
    """
    __tablename__ = 'doctors'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    
    # Personal Information
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(10))
    
    # Professional Information
    specialization = db.Column(db.String(100), nullable=False)
    sub_specialization = db.Column(db.String(100))
    qualification = db.Column(db.String(200))
    medical_license_number = db.Column(db.String(50), unique=True)
    experience_years = db.Column(db.Integer)
    joining_date = db.Column(db.Date)
    
    # Contact Information
    phone = db.Column(db.String(20))
    alternate_phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address = db.Column(db.String(200))
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    
    # Professional Details
    department = db.Column(db.String(100))
    designation = db.Column(db.String(100))
    consultation_fee = db.Column(db.Float)
    follow_up_fee = db.Column(db.Float)
    emergency_fee = db.Column(db.Float)
    
    # Availability
    available_days = db.Column(db.String(200))  # JSON string: ["Mon", "Tue", "Wed"]
    available_time_start = db.Column(db.String(10))
    available_time_end = db.Column(db.String(10))
    slot_duration = db.Column(db.Integer, default=15)  # minutes
    max_patients_per_day = db.Column(db.Integer, default=20)
    
    # Additional Information
    bio = db.Column(db.Text)
    education = db.Column(db.Text)
    awards = db.Column(db.Text)
    publications = db.Column(db.Text)
    languages_spoken = db.Column(db.String(200))  # JSON string
    profile_photo = db.Column(db.String(200))
    is_available = db.Column(db.Boolean, default=True)
    
    # Bank Details (for payroll)
    bank_name = db.Column(db.String(100))
    bank_account_number = db.Column(db.String(50))
    bank_ifsc_code = db.Column(db.String(20))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    appointments = db.relationship('Appointment', backref='doctor', lazy='dynamic', cascade='all, delete-orphan')
    prescriptions = db.relationship('Prescription', backref='doctor', lazy='dynamic', cascade='all, delete-orphan')
    doctor_schedule = db.relationship('DoctorSchedule', backref='doctor', lazy='dynamic', cascade='all, delete-orphan')
    leaves = db.relationship('Leave', backref='doctor', lazy='dynamic', cascade='all, delete-orphan')
    
    def get_full_name(self):
        """Get doctor's full name with title"""
        return f"Dr. {self.first_name} {self.last_name}"
    
    def get_available_days_list(self):
        """Get available days as list"""
        if self.available_days:
            try:
                return json.loads(self.available_days)
            except:
                return self.available_days.split(',')
        return []
    
    def set_available_days(self, days_list):
        """Set available days from list"""
        self.available_days = json.dumps(days_list)
    
    def is_available_on(self, check_date):
        """Check if doctor is available on a specific date"""
        day_name = check_date.strftime('%a')
        return day_name in self.get_available_days_list()
    
    def get_available_slots(self, date):
        """Get available time slots for a specific date"""
        if not self.is_available_on(date):
            return []
        
        # Check for leave on this date
        leave = Leave.query.filter_by(
            doctor_id=self.id,
            leave_date=date,
            status='approved'
        ).first()
        
        if leave:
            return []
        
        # Get booked appointments
        booked_slots = Appointment.query.filter_by(
            doctor_id=self.id,
            appointment_date=date,
            status='scheduled'
        ).all()
        
        booked_times = [apt.appointment_time for apt in booked_slots]
        
        # Generate available slots
        slots = []
        if self.available_time_start and self.available_time_end:
            import datetime as dt
            
            start = dt.datetime.strptime(self.available_time_start, '%I:%M %p')
            end = dt.datetime.strptime(self.available_time_end, '%I:%M %p')
            slot_duration = dt.timedelta(minutes=self.slot_duration)
            
            current = start
            while current < end:
                slot_time = current.strftime('%I:%M %p')
                if slot_time not in booked_times:
                    slots.append(slot_time)
                current += slot_duration
        
        return slots[:self.max_patients_per_day]
    
    def to_dict(self):
        """Convert doctor object to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'full_name': self.get_full_name(),
            'first_name': self.first_name,
            'last_name': self.last_name,
            'specialization': self.specialization,
            'qualification': self.qualification,
            'experience_years': self.experience_years,
            'consultation_fee': self.consultation_fee,
            'phone': self.phone,
            'email': self.email,
            'available_days': self.get_available_days_list(),
            'available_time': f"{self.available_time_start} - {self.available_time_end}",
            'is_available': self.is_available
        }
    
    def __repr__(self):
        return f'<Doctor {self.get_full_name()}>'


# ========================================
# APPOINTMENT MODELS
# ========================================

class Appointment(db.Model):
    """
    Appointment Model - Manages patient appointments
    Module 5: Appointment Module
    """
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    appointment_number = db.Column(db.String(50), unique=True)
    
    # Foreign Keys
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    
    # Appointment Details
    appointment_date = db.Column(db.Date, nullable=False)
    appointment_time = db.Column(db.String(10), nullable=False)
    appointment_type = db.Column(db.String(50), default='regular')  # regular, emergency, follow-up
    status = db.Column(db.String(20), default='scheduled')  # scheduled, confirmed, completed, cancelled, no-show
    symptoms = db.Column(db.Text)
    diagnosis = db.Column(db.Text)
    notes = db.Column(db.Text)
    
    # Waitlist Management
    token_number = db.Column(db.Integer)
    estimated_wait_time = db.Column(db.Integer)  # in minutes
    check_in_time = db.Column(db.DateTime)
    check_out_time = db.Column(db.DateTime)
    
    # Communication
    reminder_sent = db.Column(db.Boolean, default=False)
    reminder_method = db.Column(db.String(20))  # sms, email, both
    confirmed_at = db.Column(db.DateTime)
    
    # Billing
    consultation_fee = db.Column(db.Float)
    discount = db.Column(db.Float, default=0)
    total_amount = db.Column(db.Float)
    payment_status = db.Column(db.String(20), default='pending')  # pending, paid, refunded
    payment_method = db.Column(db.String(50))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    cancelled_at = db.Column(db.DateTime)
    cancellation_reason = db.Column(db.Text)
    
    # Relationships
    prescriptions = db.relationship('Prescription', backref='appointment', lazy='dynamic', cascade='all, delete-orphan')
    bill = db.relationship('Bill', backref='appointment', uselist=False, cascade='all, delete-orphan')
    
    def generate_appointment_number(self):
        """Generate unique appointment number"""
        import random
        import string
        
        prefix = 'APT'
        timestamp = datetime.now().strftime('%Y%m%d')
        random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        return f"{prefix}{timestamp}{random_chars}"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.appointment_number:
            self.appointment_number = self.generate_appointment_number()
    
    def calculate_total(self):
        """Calculate total amount after discount"""
        if self.consultation_fee and self.discount:
            return self.consultation_fee - self.discount
        return self.consultation_fee
    
    def to_dict(self):
        """Convert appointment object to dictionary"""
        return {
            'id': self.id,
            'appointment_number': self.appointment_number,
            'patient_name': self.patient.get_full_name() if self.patient else None,
            'doctor_name': self.doctor.get_full_name() if self.doctor else None,
            'date': self.appointment_date.isoformat() if self.appointment_date else None,
            'time': self.appointment_time,
            'status': self.status,
            'symptoms': self.symptoms,
            'token_number': self.token_number,
            'payment_status': self.payment_status
        }
    
    def __repr__(self):
        return f'<Appointment {self.appointment_number}>'


# ========================================
# PRESCRIPTION MODELS
# ========================================

class Prescription(db.Model):
    """
    Prescription Model - Manages doctor prescriptions
    Module 6: Prescription Module
    """
    __tablename__ = 'prescriptions'
    
    id = db.Column(db.Integer, primary_key=True)
    prescription_number = db.Column(db.String(50), unique=True)
    
    # Foreign Keys
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'))
    
    # Medicine Details
    medicine_name = db.Column(db.String(200), nullable=False)
    medicine_type = db.Column(db.String(50))  # tablet, syrup, injection, cream
    dosage = db.Column(db.String(100))
    frequency = db.Column(db.String(100))
    duration = db.Column(db.String(100))
    timing = db.Column(db.String(200))  # before/after food, morning/evening
    route = db.Column(db.String(50))  # oral, topical, intravenous
    quantity = db.Column(db.Integer)
    refill_count = db.Column(db.Integer, default=0)
    refills_used = db.Column(db.Integer, default=0)
    
    # Instructions and Description
    description = db.Column(db.Text)  # Added this field
    instructions = db.Column(db.Text)
    
    # File Upload Fields
    prescription_file = db.Column(db.String(500))  # Path to uploaded file
    file_name = db.Column(db.String(200))          # Original file name
    file_size = db.Column(db.Integer)              # File size in bytes
    file_type = db.Column(db.String(50))           # MIME type
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    dispensed = db.Column(db.Boolean, default=False)
    dispensed_date = db.Column(db.DateTime)
    dispensed_by = db.Column(db.String(100))
    
    # Validity
    valid_from = db.Column(db.Date, default=date.today)
    valid_until = db.Column(db.Date)
    
    # Timestamps
    prescribed_date = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    refills = db.relationship('PrescriptionRefill', backref='prescription', lazy='dynamic', cascade='all, delete-orphan')
    
    def generate_prescription_number(self):
        """Generate unique prescription number"""
        import random
        import string
        
        prefix = 'RX'
        timestamp = datetime.now().strftime('%Y%m%d')
        random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        return f"{prefix}{timestamp}{random_chars}"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.prescription_number:
            self.prescription_number = self.generate_prescription_number()
    
    def can_refill(self):
        """Check if prescription can be refilled"""
        return self.is_active and self.refills_used < self.refill_count
    
    def to_dict(self):
        """Convert prescription object to dictionary"""
        return {
            'id': self.id,
            'prescription_number': self.prescription_number,
            'medicine_name': self.medicine_name,
            'dosage': self.dosage,
            'frequency': self.frequency,
            'duration': self.duration,
            'instructions': self.instructions,
            'description': self.description,
            'prescribed_date': self.prescribed_date.isoformat() if self.prescribed_date else None,
            'patient_name': self.patient.get_full_name() if self.patient else None,
            'doctor_name': self.doctor.get_full_name() if self.doctor else None,
            'file_name': self.file_name,
            'file_type': self.file_type
        }
    
    def __repr__(self):
        return f'<Prescription {self.prescription_number}>'


class PrescriptionRefill(db.Model):
    """
    Prescription Refill Model - Tracks prescription refills
    """
    __tablename__ = 'prescription_refills'
    
    id = db.Column(db.Integer, primary_key=True)
    prescription_id = db.Column(db.Integer, db.ForeignKey('prescriptions.id'), nullable=False)
    refill_date = db.Column(db.DateTime, default=datetime.utcnow)
    quantity = db.Column(db.Integer)
    requested_by = db.Column(db.String(100))
    approved_by = db.Column(db.String(100))
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    notes = db.Column(db.Text)
    
    def __repr__(self):
        return f'<PrescriptionRefill {self.id}>'


# ========================================
# ADDITIONAL SUPPORTING MODELS
# ========================================

class Staff(db.Model):
    """
    Staff Model - Hospital staff information
    """
    __tablename__ = 'staff'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    employee_id = db.Column(db.String(50), unique=True)
    department = db.Column(db.String(100))
    designation = db.Column(db.String(100))
    joining_date = db.Column(db.Date)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def __repr__(self):
        return f'<Staff {self.get_full_name()}>'


class MedicalRecord(db.Model):
    """
    Medical Record Model - Stores patient medical records
    """
    __tablename__ = 'medical_records'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    record_type = db.Column(db.String(100))  # diagnosis, test, procedure, note
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    file_path = db.Column(db.String(500))
    recorded_by = db.Column(db.String(100))
    recorded_date = db.Column(db.DateTime, default=datetime.utcnow)
    is_confidential = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<MedicalRecord {self.title}>'


class LabReport(db.Model):
    """
    Lab Report Model - Stores laboratory test reports
    """
    __tablename__ = 'lab_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    test_name = db.Column(db.String(200), nullable=False)
    test_date = db.Column(db.Date, default=date.today)
    result = db.Column(db.Text)
    normal_range = db.Column(db.String(200))
    unit = db.Column(db.String(50))
    remarks = db.Column(db.Text)
    performed_by = db.Column(db.String(100))
    verified_by = db.Column(db.String(100))
    file_path = db.Column(db.String(500))
    status = db.Column(db.String(20), default='pending')  # pending, completed, verified
    
    def __repr__(self):
        return f'<LabReport {self.test_name}>'


class VitalSign(db.Model):
    """
    Vital Signs Model - Tracks patient vital signs
    """
    __tablename__ = 'vital_signs'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    
    # Vital Signs
    temperature = db.Column(db.Float)  # in Celsius
    heart_rate = db.Column(db.Integer)  # bpm
    respiratory_rate = db.Column(db.Integer)  # breaths per minute
    blood_pressure_systolic = db.Column(db.Integer)
    blood_pressure_diastolic = db.Column(db.Integer)
    oxygen_saturation = db.Column(db.Float)  # SpO2 percentage
    blood_glucose = db.Column(db.Float)  # mg/dL
    pain_level = db.Column(db.Integer)  # 1-10 scale
    
    # Measurements
    height = db.Column(db.Float)  # cm
    weight = db.Column(db.Float)  # kg
    bmi = db.Column(db.Float)
    
    # Additional
    notes = db.Column(db.Text)
    recorded_by = db.Column(db.String(100))
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def calculate_bmi(self):
        """Calculate BMI from height and weight"""
        if self.height and self.weight and self.height > 0:
            height_m = self.height / 100
            bmi = self.weight / (height_m * height_m)
            return round(bmi, 2)
        return None
    
    def __repr__(self):
        return f'<VitalSign {self.id} for Patient {self.patient_id}>'


class Bill(db.Model):
    """
    Bill Model - Manages patient billing
    """
    __tablename__ = 'bills'
    
    id = db.Column(db.Integer, primary_key=True)
    bill_number = db.Column(db.String(50), unique=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'))
    
    # Billing Details
    bill_date = db.Column(db.Date, default=date.today)
    due_date = db.Column(db.Date)
    subtotal = db.Column(db.Float, default=0)
    tax = db.Column(db.Float, default=0)
    discount = db.Column(db.Float, default=0)
    total = db.Column(db.Float, default=0)
    paid_amount = db.Column(db.Float, default=0)
    balance = db.Column(db.Float, default=0)
    
    # Payment
    payment_status = db.Column(db.String(20), default='unpaid')  # unpaid, partial, paid
    payment_method = db.Column(db.String(50))
    payment_date = db.Column(db.DateTime)
    
    # Items
    items = db.Column(db.Text)  # JSON string of bill items
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def generate_bill_number(self):
        """Generate unique bill number"""
        import random
        import string
        
        prefix = 'BILL'
        timestamp = datetime.now().strftime('%Y%m%d')
        random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        return f"{prefix}{timestamp}{random_chars}"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.bill_number:
            self.bill_number = self.generate_bill_number()
    
    def calculate_total(self):
        """Calculate total amount"""
        self.total = self.subtotal + self.tax - self.discount
        self.balance = self.total - self.paid_amount
        return self.total
    
    def __repr__(self):
        return f'<Bill {self.bill_number}>'


class DoctorSchedule(db.Model):
    """
    Doctor Schedule Model - Manages doctor daily schedules
    """
    __tablename__ = 'doctor_schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    schedule_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.String(10))
    end_time = db.Column(db.String(10))
    break_start = db.Column(db.String(10))
    break_end = db.Column(db.String(10))
    max_patients = db.Column(db.Integer)
    is_available = db.Column(db.Boolean, default=True)
    notes = db.Column(db.Text)
    
    __table_args__ = (db.UniqueConstraint('doctor_id', 'schedule_date', name='unique_doctor_schedule'),)
    
    def __repr__(self):
        return f'<DoctorSchedule {self.doctor_id} on {self.schedule_date}>'


class Leave(db.Model):
    """
    Leave Model - Manages doctor/staff leaves
    """
    __tablename__ = 'leaves'
    
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'))
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'))
    leave_type = db.Column(db.String(50))  # sick, casual, annual, emergency
    leave_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    approved_by = db.Column(db.String(100))
    applied_on = db.Column(db.DateTime, default=datetime.utcnow)
    approved_on = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Leave {self.leave_type} on {self.leave_date}>'


class Notification(db.Model):
    """
    Notification Model - System notifications
    """
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200))
    message = db.Column(db.Text)
    notification_type = db.Column(db.String(50))  # appointment, prescription, bill, system
    reference_id = db.Column(db.Integer)  # ID of related record
    reference_type = db.Column(db.String(50))  # appointment, prescription, etc.
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    read_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Notification {self.title}>'


class ActivityLog(db.Model):
    """
    Activity Log Model - Tracks user activities
    """
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(100))  # create, update, delete, view
    module = db.Column(db.String(100))  # patient, doctor, appointment, etc.
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    user_agent = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ActivityLog {self.action} on {self.module}>'


class Department(db.Model):
    """
    Department Model - Hospital departments
    """
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    code = db.Column(db.String(20), unique=True)
    description = db.Column(db.Text)
    head_of_department = db.Column(db.String(100))
    location = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    total_beds = db.Column(db.Integer, default=0)
    available_beds = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Department {self.name}>'


# ========================================
# INITIALIZATION FUNCTION
# ========================================

def create_sample_data():
    """
    Create sample data for testing
    """
    try:
        # Check if admin user exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            # Create admin user
            admin = User(
                username='admin',
                email='admin@hospital.com',
                first_name='Admin',
                last_name='User',
                role='admin',
                is_verified=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            # Create sample departments
            departments = [
                Department(name='Cardiology', code='CARD', location='Block A, 1st Floor'),
                Department(name='Neurology', code='NEUR', location='Block A, 2nd Floor'),
                Department(name='Pediatrics', code='PED', location='Block B, 1st Floor'),
                Department(name='Orthopedics', code='ORTH', location='Block B, 2nd Floor'),
                Department(name='Radiology', code='RAD', location='Block C, Ground Floor'),
            ]
            
            for dept in departments:
                db.session.add(dept)
            
            db.session.commit()
            print("✅ Sample data created successfully!")
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error creating sample data: {str(e)}")