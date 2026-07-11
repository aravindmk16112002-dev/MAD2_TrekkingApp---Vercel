from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import User, Trek, Booking, StaffProfile
from functools import wraps

staff_bp = Blueprint('staff', __name__)


def staff_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        if not user or user.role not in ('staff', 'admin'):
            return jsonify({'error': 'Staff access required'}), 403
        return fn(*args, **kwargs)
    return wrapper


def invalidate_trek_cache():
    try:
        from app import cache_delete_pattern
        cache_delete_pattern('treks:*')
        cache_delete_pattern('trek:*')
    except Exception:
        pass


@staff_bp.route('/dashboard', methods=['GET'])
@staff_required
def dashboard():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    profile = user.staff_profile

    if not profile:
        return jsonify({'error': 'Staff profile not found'}), 404

    assigned_treks = Trek.query.filter_by(assigned_staff_id=profile.id).all()
    trek_data = []
    for t in assigned_treks:
        td = t.to_dict()
        td['registered_users'] = Booking.query.filter_by(
            trek_id=t.id, status='Booked'
        ).count()
        trek_data.append(td)

    return jsonify({
        'staff': profile.to_dict(),
        'assigned_treks': trek_data,
        'total_assigned': len(assigned_treks),
    }), 200


@staff_bp.route('/treks', methods=['GET'])
@staff_required
def my_treks():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    profile = user.staff_profile
    if not profile:
        return jsonify({'error': 'Staff profile not found'}), 404

    treks = Trek.query.filter_by(assigned_staff_id=profile.id).all()
    result = []
    for t in treks:
        td = t.to_dict()
        td['registered_users'] = Booking.query.filter_by(
            trek_id=t.id, status='Booked'
        ).count()
        result.append(td)
    return jsonify({'treks': result}), 200


@staff_bp.route('/treks/<int:trek_id>', methods=['PUT'])
@staff_required
def update_trek(trek_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    profile = user.staff_profile

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404

    # Only assigned staff (or admin) can update
    if user.role != 'admin' and (not profile or trek.assigned_staff_id != profile.id):
        return jsonify({'error': 'You are not assigned to this trek'}), 403

    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    if 'available_slots' in data:
        slots = int(data['available_slots'])
        if slots < 0:
            return jsonify({'error': 'Slots cannot be negative'}), 400
        if slots > trek.total_slots:
            return jsonify({'error': 'Cannot exceed total slots'}), 400
        trek.available_slots = slots

    if 'status' in data:
        allowed = ('Open', 'Closed', 'Completed')
        if data['status'] not in allowed:
            return jsonify({'error': f'Status must be one of {allowed}'}), 400
        trek.status = data['status']

    db.session.commit()
    invalidate_trek_cache()
    return jsonify({'message': 'Trek updated', 'trek': trek.to_dict()}), 200


@staff_bp.route('/treks/<int:trek_id>/participants', methods=['GET'])
@staff_required
def trek_participants(trek_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    profile = user.staff_profile

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404

    if user.role != 'admin' and (not profile or trek.assigned_staff_id != profile.id):
        return jsonify({'error': 'You are not assigned to this trek'}), 403

    bookings = Booking.query.filter_by(trek_id=trek_id).all()
    return jsonify({
        'trek': trek.to_dict(),
        'participants': [b.to_dict() for b in bookings],
        'total': len(bookings),
    }), 200


@staff_bp.route('/treks/<int:trek_id>/complete', methods=['POST'])
@staff_required
def mark_complete(trek_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    profile = user.staff_profile

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404

    if user.role != 'admin' and (not profile or trek.assigned_staff_id != profile.id):
        return jsonify({'error': 'You are not assigned to this trek'}), 403

    trek.status = 'Completed'
    # Mark all active bookings as completed
    Booking.query.filter_by(trek_id=trek_id, status='Booked').update({'status': 'Completed'})
    db.session.commit()
    invalidate_trek_cache()
    return jsonify({'message': 'Trek marked as completed'}), 200
