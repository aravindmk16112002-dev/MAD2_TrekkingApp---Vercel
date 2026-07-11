from flask import Flask, jsonify
from config import Config
from extensions import db, jwt, cors, mail
import redis
import json


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Init extensions
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(
        app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True
    )
    mail.init_app(app)

    # Register blueprints
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.staff import staff_bp
    from routes.user import user_bp
    from routes.treks import treks_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(staff_bp, url_prefix="/api/staff")
    app.register_blueprint(user_bp, url_prefix="/api/user")
    app.register_blueprint(treks_bp, url_prefix="/api/treks")

    # JWT error handlers
    @jwt.unauthorized_loader
    def unauthorized_callback(reason):
        return jsonify({"error": "Unauthorized", "message": reason}), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_data):
        return (
            jsonify({"error": "Token expired", "message": "Please log in again"}),
            401,
        )

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({"error": "Invalid token", "message": reason}), 401

    # Wire Celery
    from jobs.celery_app import make_celery

    celery = make_celery(app)
    from jobs.tasks import register_tasks

    register_tasks(celery, app, mail)
    app.celery = celery  # expose for celery_worker.py

    with app.app_context():
        db.create_all()
        seed_admin(app)

    return app


def seed_admin(app):
    """Create the one and only admin if not exists."""
    from models import User
    from config import Config

    admin = User.query.filter_by(role="admin").first()
    if not admin:
        admin = User(
            name="Admin",
            email=Config.ADMIN_EMAIL,
            role="admin",
            is_active=True,
        )
        admin.set_password(Config.ADMIN_PASSWORD)
        db.session.add(admin)
        db.session.commit()
        print(f"[SEED] Admin created: {Config.ADMIN_EMAIL} / {Config.ADMIN_PASSWORD}")


# Redis cache helper
def get_redis():
    try:
        r = redis.from_url(Config.REDIS_URL, decode_responses=True)
        r.ping()
        return r
    except Exception:
        return None


def cache_get(key):
    r = get_redis()
    if r:
        val = r.get(key)
        if val:
            return json.loads(val)
    return None


def cache_set(key, value, ttl=300):
    r = get_redis()
    if r:
        r.setex(key, ttl, json.dumps(value))


def cache_delete(key):
    r = get_redis()
    if r:
        r.delete(key)


def cache_delete_pattern(pattern):
    r = get_redis()
    if r:
        keys = r.keys(pattern)
        if keys:
            r.delete(*keys)


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
