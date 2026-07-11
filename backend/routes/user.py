from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import User, Trek, Booking
from functools import wraps
import csv, io
from datetime import datetime, timezone

user_bp = Blueprint('user', __name__)


def user_required(fn):
    """Allows any authenticated, active, non-blacklisted user (any role)."""
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        if not user.is_active or user.is_blacklisted:
            return jsonify({'error': 'Account is not active'}), 403
        return fn(*args, **kwargs)
    return wrapper


def trekker_required(fn):
    """Only allows users with role='user'."""
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        if user.role != 'user':
            return jsonify({'error': 'Trekker access only'}), 403
        if not user.is_active or user.is_blacklisted:
            return jsonify({'error': 'Account is not active'}), 403
        return fn(*args, **kwargs)
    return wrapper


@user_bp.route('/dashboard', methods=['GET'])
@trekker_required
def dashboard():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    # Get recent 5 bookings ordered by date desc
    bookings = Booking.query.filter_by(user_id=user_id).order_by(
        Booking.booking_date.desc()
    ).all()

    active_bookings = [b for b in bookings if b.status == 'Booked']
    completed_bookings = [b for b in bookings if b.status == 'Completed']
    open_treks = Trek.query.filter_by(status='Open').count()

    return jsonify({
        'user': user.to_dict(),
        'total_bookings': len(bookings),
        'active_bookings': len(active_bookings),
        'completed_treks': len(completed_bookings),
        'open_treks': open_treks,
        'recent_bookings': [b.to_dict() for b in bookings[:5]],
    }), 200


@user_bp.route('/bookings', methods=['GET'])
@trekker_required
def my_bookings():
    user_id = int(get_jwt_identity())
    status = request.args.get('status', '')
    query = Booking.query.filter_by(user_id=user_id)
    if status:
        query = query.filter_by(status=status)
    bookings = query.order_by(Booking.booking_date.desc()).all()
    return jsonify({'bookings': [b.to_dict() for b in bookings]}), 200


@user_bp.route('/bookings', methods=['POST'])
@trekker_required
def book_trek():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    trek_id = data.get('trek_id')
    if not trek_id:
        return jsonify({'error': 'trek_id is required'}), 400

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404

    if trek.status != 'Open':
        return jsonify({'error': 'Trek is not open for booking'}), 400
    
    # Validate trek dates
    from datetime import date
    today = date.today()
    if trek.start_date and trek.start_date < today:
        return jsonify({'error': 'Trek has already started'}), 400
    if trek.end_date and trek.end_date < today:
        return jsonify({'error': 'Trek has already completed'}), 400

    participants = int(data.get('participants', 1))
    if participants < 1:
        return jsonify({'error': 'Participants must be at least 1'}), 400

    # Check slot availability
    if trek.available_slots < participants:
        return jsonify({'error': f'Only {trek.available_slots} slots available'}), 400

    # Prevent duplicate booking — allow re-booking only if previously cancelled
    existing = Booking.query.filter_by(user_id=user_id, trek_id=trek_id).first()
    if existing:
        if existing.status == 'Cancelled':
            # Re-activate the cancelled booking
            existing.status = 'Booked'
            existing.participants = participants
            existing.payment_status = 'Pending'
            existing.payment_amount = trek.price * participants
            existing.booking_date = datetime.now(timezone.utc)
            existing.notes = data.get('notes', '')
            booking = existing
        else:
            return jsonify({'error': 'You have already booked this trek'}), 409
    else:
        booking = Booking(
            user_id=user_id,
            trek_id=trek_id,
            participants=participants,
            payment_amount=trek.price * participants,
            notes=data.get('notes', ''),
        )
        db.session.add(booking)

    trek.available_slots -= participants
    db.session.commit()
    return jsonify({'message': 'Trek booked successfully', 'booking': booking.to_dict()}), 201


# NOTE: Static routes (/export, /export-async) MUST be defined before
# parameterised routes (/<int:booking_id>/...) to avoid routing conflicts.

@user_bp.route('/bookings/export', methods=['GET'])
@trekker_required
def export_bookings():
    """Direct CSV download of booking history."""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    bookings = Booking.query.filter_by(user_id=user_id).order_by(
        Booking.booking_date.desc()
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'Booking ID', 'User ID', 'Trek Name', 'Location',
        'Difficulty', 'Start Date', 'End Date',
        'Booking Date', 'Status', 'Payment Status', 'Amount', 'Participants'
    ])
    for b in bookings:
        writer.writerow([
            b.id, b.user_id,
            b.trek.name if b.trek else '',
            b.trek.location if b.trek else '',
            b.trek.difficulty if b.trek else '',
            b.trek.start_date.isoformat() if b.trek and b.trek.start_date else '',
            b.trek.end_date.isoformat() if b.trek and b.trek.end_date else '',
            b.booking_date.isoformat() if b.booking_date else '',
            b.status, b.payment_status, b.payment_amount, b.participants
        ])

    output.seek(0)
    filename = f'booking_history_{user.name}_{datetime.now().strftime("%Y%m%d")}.csv'
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=filename
    )


@user_bp.route('/bookings/export-async', methods=['POST'])
@trekker_required
def export_bookings_async():
    """Trigger async CSV export via Celery; falls back to direct download."""
    user_id = int(get_jwt_identity())
    try:
        from app import celery
        task = celery.send_task('jobs.tasks.export_user_bookings_csv', args=[user_id])
        return jsonify({
            'message': 'Export started. You will receive an email when ready.',
            'task_id': task.id
        }), 202
    except Exception:
        return export_bookings()


@user_bp.route('/bookings/<int:booking_id>/cancel', methods=['POST'])
@trekker_required
def cancel_booking(booking_id):
    user_id = int(get_jwt_identity())
    booking = Booking.query.get(booking_id)

    if not booking or booking.user_id != user_id:
        return jsonify({'error': 'Booking not found'}), 404

    if booking.status != 'Booked':
        return jsonify({'error': 'Only active bookings can be cancelled'}), 400

    trek = booking.trek
    trek.available_slots += booking.participants
    booking.status = 'Cancelled'
    booking.payment_status = 'Refunded'
    db.session.commit()
    return jsonify({'message': 'Booking cancelled', 'booking': booking.to_dict()}), 200


@user_bp.route('/history', methods=['GET'])
@trekker_required
def trekking_history():
    user_id = int(get_jwt_identity())
    bookings = Booking.query.filter_by(
        user_id=user_id, status='Completed'
    ).order_by(Booking.booking_date.desc()).all()
    return jsonify({'history': [b.to_dict() for b in bookings]}), 200
