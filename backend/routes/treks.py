from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from extensions import db
from models import Trek, User
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

treks_bp = Blueprint('treks', __name__)


def get_cache():
    try:
        from app import cache_get, cache_set, cache_delete_pattern
        return cache_get, cache_set, cache_delete_pattern
    except Exception:
        return lambda k: None, lambda k, v, t=300: None, lambda p: None


@treks_bp.route('/', methods=['GET'])
def list_treks():
    """Public: list open/approved treks with search & filter."""
    cache_get, cache_set, _ = get_cache()

    difficulty = request.args.get('difficulty', '')
    location = request.args.get('location', '')
    duration = request.args.get('duration', '')
    search = request.args.get('search', '')
    status = request.args.get('status', 'Open')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))

    cache_key = f"treks:list:{difficulty}:{location}:{duration}:{search}:{status}:{page}"
    cached = cache_get(cache_key)
    if cached:
        return jsonify(cached), 200

    query = Trek.query

    # Public only sees Open treks unless authenticated
    try:
        verify_jwt_in_request(optional=True)
        user_id = get_jwt_identity()
        if user_id:
            user = User.query.get(int(user_id))
            if user and user.role in ('admin', 'staff'):
                if status:
                    query = query.filter(Trek.status == status)
            else:
                query = query.filter(Trek.status == 'Open')
        else:
            query = query.filter(Trek.status == 'Open')
    except Exception:
        query = query.filter(Trek.status == 'Open')

    if difficulty:
        query = query.filter(Trek.difficulty == difficulty)
    if location:
        query = query.filter(Trek.location.ilike(f'%{location}%'))
    if duration:
        query = query.filter(Trek.duration == int(duration))
    if search:
        query = query.filter(
            Trek.name.ilike(f'%{search}%') |
            Trek.location.ilike(f'%{search}%') |
            Trek.description.ilike(f'%{search}%')
        )

    total = query.count()
    treks = query.order_by(Trek.start_date.asc()).offset((page - 1) * per_page).limit(per_page).all()

    result = {
        'treks': [t.to_dict() for t in treks],
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': (total + per_page - 1) // per_page
    }
    cache_set(cache_key, result, 180)
    return jsonify(result), 200


@treks_bp.route('/stats', methods=['GET'])
def public_stats():
    """Public stats for the homepage hero section."""
    from sqlalchemy import func
    cache_get, cache_set, _ = get_cache()
    cache_key = 'treks:public_stats'
    cached = cache_get(cache_key)
    if cached:
        return jsonify(cached), 200

    open_treks = Trek.query.filter_by(status='Open').count()
    total_treks = Trek.query.count()
    from models import Booking
    total_bookings = db.session.query(func.count(Booking.id)).scalar()

    result = {
        'open_treks': open_treks,
        'total_treks': total_treks,
        'total_bookings': total_bookings,
    }
    cache_set(cache_key, result, 120)
    return jsonify(result), 200



@treks_bp.route('/<int:trek_id>', methods=['GET'])
def get_trek(trek_id):
    """Get single trek details."""
    cache_get, cache_set, _ = get_cache()
    cache_key = f"trek:{trek_id}"
    cached = cache_get(cache_key)
    if cached:
        return jsonify(cached), 200

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404

    result = trek.to_dict()
    cache_set(cache_key, result, 300)
    return jsonify(result), 200
