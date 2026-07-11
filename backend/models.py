from extensions import db
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    phone = db.Column(db.String(20))
    role = db.Column(db.String(20), nullable=False, default='user')
    # role: 'admin', 'staff', 'user'
    is_active = db.Column(db.Boolean, default=True)
    is_blacklisted = db.Column(db.Boolean, default=False)
    profile_pic = db.Column(db.String(256))
    emergency_contact = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    bookings = db.relationship('Booking', backref='user', lazy=True,
                               foreign_keys='Booking.user_id')
    staff_profile = db.relationship('StaffProfile', backref='user', uselist=False, lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'role': self.role,
            'is_active': self.is_active,
            'is_blacklisted': self.is_blacklisted,
            'emergency_contact': self.emergency_contact,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class StaffProfile(db.Model):
    __tablename__ = 'staff_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    bio = db.Column(db.Text)
    expertise = db.Column(db.String(200))
    certifications = db.Column(db.String(300))
    years_experience = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='active')  # active / inactive
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        user = self.user
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': user.name if user else '',
            'email': user.email if user else '',
            'phone': user.phone if user else '',
            'bio': self.bio,
            'expertise': self.expertise,
            'certifications': self.certifications,
            'years_experience': self.years_experience,
            'status': self.status,
            'is_active': user.is_active if user else False,
            'is_blacklisted': user.is_blacklisted if user else False,
            'assigned_trek_count': len(self.assigned_treks),
        }


class Trek(db.Model):
    __tablename__ = 'treks'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    difficulty = db.Column(db.String(20), nullable=False)  # Easy / Moderate / Hard
    duration = db.Column(db.Integer, nullable=False)        # in days
    total_slots = db.Column(db.Integer, nullable=False, default=20)
    available_slots = db.Column(db.Integer, nullable=False, default=20)
    price = db.Column(db.Float, default=0.0)
    altitude = db.Column(db.String(50))
    meeting_point = db.Column(db.String(200))
    what_to_bring = db.Column(db.Text)
    status = db.Column(db.String(20), default='Pending')
    # Pending / Approved / Open / Closed / Completed
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    assigned_staff_id = db.Column(db.Integer, db.ForeignKey('staff_profiles.id'), nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    assigned_staff = db.relationship('StaffProfile', backref='assigned_treks', lazy=True)
    bookings = db.relationship('Booking', backref='trek', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'location': self.location,
            'description': self.description,
            'difficulty': self.difficulty,
            'duration': self.duration,
            'total_slots': self.total_slots,
            'available_slots': self.available_slots,
            'price': self.price,
            'altitude': self.altitude,
            'meeting_point': self.meeting_point,
            'what_to_bring': self.what_to_bring,
            'status': self.status,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'assigned_staff_id': self.assigned_staff_id,
            'assigned_staff_name': self.assigned_staff.user.name if self.assigned_staff else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Booking(db.Model):
    __tablename__ = 'bookings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey('treks.id'), nullable=False)
    booking_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.String(20), default='Booked')  # Booked / Cancelled / Completed
    payment_status = db.Column(db.String(20), default='Pending')  # Pending / Paid / Refunded
    payment_amount = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text)
    participants = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        db.UniqueConstraint('user_id', 'trek_id', name='unique_user_trek_booking'),
    )

    def to_dict(self):
        trek = self.trek
        user = self.user
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': user.name if user else '',
            'user_email': user.email if user else '',
            'trek_id': self.trek_id,
            'trek_name': trek.name if trek else '',
            'trek_location': trek.location if trek else '',
            'trek_difficulty': trek.difficulty if trek else '',
            'trek_start_date': trek.start_date.isoformat() if trek and trek.start_date else None,
            'trek_end_date': trek.end_date.isoformat() if trek and trek.end_date else None,
            'booking_date': self.booking_date.isoformat() if self.booking_date else None,
            'status': self.status,
            'payment_status': self.payment_status,
            'payment_amount': self.payment_amount,
            'participants': self.participants,
            'notes': self.notes,
        }
