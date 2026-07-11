from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import User, Trek, Booking, StaffProfile
from functools import wraps
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

admin_bp = Blueprint('admin', __name__)


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        if not user or user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return fn(*args, **kwargs)
    return wrapper


def invalidate_trek_cache():
    try:
        from app import cache_delete_pattern
        cache_delete_pattern('treks:*')
        cache_delete_pattern('trek:*')
    except Exception:
        pass


# ── Dashboard ──────────────────────────────────────────────────────────────────

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    total_treks = Trek.query.count()
    total_users = User.query.filter_by(role='user').count()
    total_staff = User.query.filter_by(role='staff').count()
    total_bookings = Booking.query.count()
    active_bookings = Booking.query.filter_by(status='Booked').count()
    open_treks = Trek.query.filter_by(status='Open').count()
    completed_treks = Trek.query.filter_by(status='Completed').count()

    # Popular treks (top 5 by bookings)
    from sqlalchemy import func
    popular = (
        db.session.query(Trek.name, func.count(Booking.id).label('cnt'))
        .join(Booking, Trek.id == Booking.trek_id)
        .group_by(Trek.id)
        .order_by(func.count(Booking.id).desc())
        .limit(5)
        .all()
    )

    return jsonify({
        'total_treks': total_treks,
        'total_users': total_users,
        'total_staff': total_staff,
        'total_bookings': total_bookings,
        'active_bookings': active_bookings,
        'open_treks': open_treks,
        'completed_treks': completed_treks,
        'popular_treks': [{'name': p[0], 'bookings': p[1]} for p in popular],
    }), 200


# ── Trek Management ────────────────────────────────────────────────────────────

@admin_bp.route('/treks', methods=['GET'])
@admin_required
def list_all_treks():
    search = request.args.get('search', '')
    status = request.args.get('status', '')
    query = Trek.query
    if search:
        query = query.filter(
            Trek.name.ilike(f'%{search}%') | Trek.location.ilike(f'%{search}%')
        )
    if status:
        query = query.filter(Trek.status == status)
    treks = query.order_by(Trek.created_at.desc()).all()
    return jsonify({'treks': [t.to_dict() for t in treks]}), 200


@admin_bp.route('/treks', methods=['POST'])
@admin_required
def create_trek():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    required = ['name', 'location', 'difficulty', 'duration', 'total_slots']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    if data['difficulty'] not in ('Easy', 'Moderate', 'Hard'):
        return jsonify({'error': 'Difficulty must be Easy, Moderate, or Hard'}), 400

    from datetime import date, datetime
    start_date = None
    end_date = None
    if data.get('start_date'):
        start_date = date.fromisoformat(data['start_date'])
    if data.get('end_date'):
        end_date = date.fromisoformat(data['end_date'])
    
    # Validate date range
    if start_date and end_date:
        if end_date < start_date:
            return jsonify({'error': 'End date must be after or equal to start date'}), 400
    if start_date and start_date < date.today():
        return jsonify({'error': 'Start date cannot be in the past'}), 400

    user_id = int(get_jwt_identity())
    slots = int(data['total_slots'])

    trek = Trek(
        name=data['name'].strip(),
        location=data['location'].strip(),
        description=data.get('description', ''),
        difficulty=data['difficulty'],
        duration=int(data['duration']),
        total_slots=slots,
        available_slots=slots,
        price=float(data.get('price', 0)),
        altitude=data.get('altitude', ''),
        meeting_point=data.get('meeting_point', ''),
        what_to_bring=data.get('what_to_bring', ''),
        status='Pending',
        start_date=start_date,
        end_date=end_date,
        created_by=user_id,
    )
    db.session.add(trek)
    db.session.commit()
    invalidate_trek_cache()
    return jsonify({'message': 'Trek created', 'trek': trek.to_dict()}), 201


@admin_bp.route('/treks/<int:trek_id>', methods=['PUT'])
@admin_required
def update_trek(trek_id):
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404

    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    from datetime import date, datetime
    updatable = ['name', 'location', 'description', 'difficulty', 'duration',
                 'price', 'altitude', 'meeting_point', 'what_to_bring', 'status']
    for field in updatable:
        if field in data:
            setattr(trek, field, data[field])

    if 'total_slots' in data:
        new_total = int(data['total_slots'])
        if new_total < 1:
            return jsonify({'error': 'Total slots must be at least 1'}), 400
        booked = trek.total_slots - trek.available_slots
        if new_total < booked:
            return jsonify({'error': f'Cannot reduce total slots below {booked} already booked slots'}), 400
        trek.total_slots = new_total
        trek.available_slots = new_total - booked

    # Validate and update dates
    new_start_date = trek.start_date
    new_end_date = trek.end_date
    if 'start_date' in data and data['start_date']:
        new_start_date = date.fromisoformat(data['start_date'])
        if new_start_date < date.today():
            return jsonify({'error': 'Start date cannot be in the past'}), 400
    if 'end_date' in data and data['end_date']:
        new_end_date = date.fromisoformat(data['end_date'])
    
    # Validate date range after updates
    if new_start_date and new_end_date:
        if new_end_date < new_start_date:
            return jsonify({'error': 'End date must be after or equal to start date'}), 400
    
    trek.start_date = new_start_date
    trek.end_date = new_end_date

    db.session.commit()
    invalidate_trek_cache()
    return jsonify({'message': 'Trek updated', 'trek': trek.to_dict()}), 200


@admin_bp.route('/treks/<int:trek_id>', methods=['DELETE'])
@admin_required
def delete_trek(trek_id):
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404
    db.session.delete(trek)
    db.session.commit()
    invalidate_trek_cache()
    return jsonify({'message': 'Trek deleted'}), 200


@admin_bp.route('/treks/<int:trek_id>/assign-staff', methods=['POST'])
@admin_required
def assign_staff(trek_id):
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404

    data = request.get_json()
    staff_id = data.get('staff_id')
    if not staff_id:
        return jsonify({'error': 'staff_id is required'}), 400

    staff = StaffProfile.query.get(staff_id)
    if not staff:
        return jsonify({'error': 'Staff not found'}), 404

    trek.assigned_staff_id = staff_id
    if trek.status == 'Pending':
        trek.status = 'Approved'
    db.session.commit()
    invalidate_trek_cache()
    return jsonify({'message': 'Staff assigned', 'trek': trek.to_dict()}), 200


# ── Staff Management ───────────────────────────────────────────────────────────

@admin_bp.route('/staff', methods=['GET'])
@admin_required
def list_staff():
    search = request.args.get('search', '')
    query = User.query.filter_by(role='staff')
    if search:
        query = query.filter(
            User.name.ilike(f'%{search}%') | User.email.ilike(f'%{search}%')
        )
    staff_users = query.all()
    result = []
    for u in staff_users:
        d = u.to_dict()
        if u.staff_profile:
            d['staff_profile'] = u.staff_profile.to_dict()
        result.append(d)
    return jsonify({'staff': result}), 200


@admin_bp.route('/staff', methods=['POST'])
@admin_required
def create_staff():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    phone = data.get('phone', '').strip()

    if not name or not email or not password:
        return jsonify({'error': 'Name, email, and password are required'}), 400
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 409

    user = User(name=name, email=email, phone=phone, role='staff', is_active=True)
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    profile = StaffProfile(
        user_id=user.id,
        bio=data.get('bio', ''),
        expertise=data.get('expertise', ''),
        certifications=data.get('certifications', ''),
        years_experience=int(data.get('years_experience', 0)),
        status='active',
    )
    db.session.add(profile)
    db.session.commit()
    return jsonify({'message': 'Staff created', 'staff': profile.to_dict()}), 201


@admin_bp.route('/staff/<int:staff_id>', methods=['PUT'])
@admin_required
def update_staff(staff_id):
    profile = StaffProfile.query.get(staff_id)
    if not profile:
        return jsonify({'error': 'Staff not found'}), 404

    data = request.get_json()
    user = profile.user

    if 'name' in data:
        user.name = data['name'].strip()
    if 'phone' in data:
        user.phone = data['phone'].strip()
    if 'bio' in data:
        profile.bio = data['bio']
    if 'expertise' in data:
        profile.expertise = data['expertise']
    if 'certifications' in data:
        profile.certifications = data['certifications']
    if 'years_experience' in data:
        profile.years_experience = int(data['years_experience'])
    if 'password' in data and data['password']:
        user.set_password(data['password'])

    db.session.commit()
    return jsonify({'message': 'Staff updated', 'staff': profile.to_dict()}), 200


@admin_bp.route('/staff/<int:staff_id>', methods=['DELETE'])
@admin_required
def delete_staff(staff_id):
    profile = StaffProfile.query.get(staff_id)
    if not profile:
        return jsonify({'error': 'Staff not found'}), 404

    # Unassign from any treks first
    Trek.query.filter_by(assigned_staff_id=staff_id).update({'assigned_staff_id': None})

    user = profile.user
    db.session.delete(profile)
    db.session.flush()   # flush profile deletion before user
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'Staff deleted'}), 200


@admin_bp.route('/staff/<int:staff_id>/toggle-active', methods=['POST'])
@admin_required
def toggle_staff_active(staff_id):
    profile = StaffProfile.query.get(staff_id)
    if not profile:
        return jsonify({'error': 'Staff not found'}), 404
    
    current_user_id = int(get_jwt_identity())
    if profile.user_id == current_user_id:
        return jsonify({'error': 'Cannot modify your own account'}), 403
    
    profile.user.is_active = not profile.user.is_active
    db.session.commit()
    status = 'activated' if profile.user.is_active else 'deactivated'
    return jsonify({'message': f'Staff {status}', 'staff': profile.to_dict()}), 200


@admin_bp.route('/staff/<int:staff_id>/toggle-blacklist', methods=['POST'])
@admin_required
def toggle_staff_blacklist(staff_id):
    profile = StaffProfile.query.get(staff_id)
    if not profile:
        return jsonify({'error': 'Staff not found'}), 404
    
    current_user_id = int(get_jwt_identity())
    if profile.user_id == current_user_id:
        return jsonify({'error': 'Cannot modify your own account'}), 403
    
    profile.user.is_blacklisted = not profile.user.is_blacklisted
    if profile.user.is_blacklisted:
        profile.user.is_active = False
    db.session.commit()
    status = 'blacklisted' if profile.user.is_blacklisted else 'removed from blacklist'
    return jsonify({'message': f'Staff {status}', 'staff': profile.to_dict()}), 200


# ── User Management ────────────────────────────────────────────────────────────

@admin_bp.route('/users', methods=['GET'])
@admin_required
def list_users():
    search = request.args.get('search', '')
    query = User.query.filter_by(role='user')
    if search:
        query = query.filter(
            User.name.ilike(f'%{search}%') | User.email.ilike(f'%{search}%')
        )
    users = query.all()
    return jsonify({'users': [u.to_dict() for u in users]}), 200


@admin_bp.route('/users/<int:user_id>/toggle-active', methods=['POST'])
@admin_required
def toggle_user_active(user_id):
    current_user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or user.role == 'admin':
        return jsonify({'error': 'User not found'}), 404
    if user_id == current_user_id:
        return jsonify({'error': 'Cannot modify your own account'}), 403
    user.is_active = not user.is_active
    db.session.commit()
    status = 'activated' if user.is_active else 'deactivated'
    return jsonify({'message': f'User {status}', 'user': user.to_dict()}), 200


@admin_bp.route('/users/<int:user_id>/toggle-blacklist', methods=['POST'])
@admin_required
def toggle_blacklist(user_id):
    current_user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or user.role == 'admin':
        return jsonify({'error': 'User not found'}), 404
    if user_id == current_user_id:
        return jsonify({'error': 'Cannot modify your own account'}), 403
    user.is_blacklisted = not user.is_blacklisted
    if user.is_blacklisted:
        user.is_active = False
    db.session.commit()
    status = 'blacklisted' if user.is_blacklisted else 'removed from blacklist'
    return jsonify({'message': f'User {status}', 'user': user.to_dict()}), 200


# ── Bookings ───────────────────────────────────────────────────────────────────

@admin_bp.route('/bookings', methods=['GET'])
@admin_required
def list_all_bookings():
    trek_id = request.args.get('trek_id')
    status = request.args.get('status')
    query = Booking.query
    if trek_id:
        query = query.filter_by(trek_id=int(trek_id))
    if status:
        query = query.filter_by(status=status)
    bookings = query.order_by(Booking.booking_date.desc()).all()
    return jsonify({'bookings': [b.to_dict() for b in bookings]}), 200


# ── Reports ────────────────────────────────────────────────────────────────────

@admin_bp.route('/reports/stats', methods=['GET'])
@admin_required
def stats():
    from sqlalchemy import func
    from datetime import datetime, timedelta

    # Trek status breakdown
    status_counts = db.session.query(
        Trek.status, func.count(Trek.id)
    ).group_by(Trek.status).all()

    # Monthly bookings (last 6 months)
    six_months_ago = datetime.utcnow() - timedelta(days=180)
    monthly = db.session.query(
        func.strftime('%Y-%m', Booking.booking_date).label('month'),
        func.count(Booking.id).label('count')
    ).filter(Booking.booking_date >= six_months_ago).group_by('month').all()

    # Difficulty distribution
    diff_counts = db.session.query(
        Trek.difficulty, func.count(Trek.id)
    ).group_by(Trek.difficulty).all()

    return jsonify({
        'trek_status': [{'status': s, 'count': c} for s, c in status_counts],
        'monthly_bookings': [{'month': m, 'count': c} for m, c in monthly],
        'difficulty_distribution': [{'difficulty': d, 'count': c} for d, c in diff_counts],
    }), 200
