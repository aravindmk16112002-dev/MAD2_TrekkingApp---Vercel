"""
Celery tasks for TMA:
  - Daily reminders to users about upcoming treks
  - Monthly activity report to admin
  - Async CSV export for users
"""
import csv
import io
from datetime import datetime, timedelta, timezone

from flask_mail import Message


def register_tasks(celery, app, mail_instance):

    @celery.task(name='jobs.tasks.send_daily_reminders')
    def send_daily_reminders():
        """Send daily reminders to users with treks starting in the next 3 days."""
        with app.app_context():
            from models import Booking, Trek, User
            from extensions import db

            today = datetime.now(timezone.utc).date()
            upcoming = today + timedelta(days=3)

            bookings = (
                db.session.query(Booking)
                .join(Trek)
                .filter(
                    Trek.start_date >= today,
                    Trek.start_date <= upcoming,
                    Booking.status == 'Booked',
                )
                .all()
            )

            sent = 0
            for booking in bookings:
                user = booking.user
                trek = booking.trek
                if not user or not trek:
                    continue
                try:
                    msg = Message(
                        subject=f'Reminder: Your trek "{trek.name}" starts soon!',
                        recipients=[user.email],
                        html=f"""
                        <h2>Trek Reminder</h2>
                        <p>Hi {user.name},</p>
                        <p>Your trek <strong>{trek.name}</strong> starts on
                        <strong>{trek.start_date}</strong>.</p>
                        <ul>
                          <li>Location: {trek.location}</li>
                          <li>Meeting Point: {trek.meeting_point or 'TBD'}</li>
                          <li>What to bring: {trek.what_to_bring or 'Check with organizer'}</li>
                        </ul>
                        <p>Have a great trek!</p>
                        <p>— TMA Team</p>
                        """
                    )
                    mail_instance.send(msg)
                    sent += 1
                except Exception as e:
                    print(f"[MAIL ERROR] {user.email}: {e}")

            return {'sent': sent}

    @celery.task(name='jobs.tasks.send_monthly_report')
    def send_monthly_report():
        """Generate and email monthly activity report to admin."""
        with app.app_context():
            from models import Trek, Booking, User
            from extensions import db
            from sqlalchemy import func
            from config import Config

            now = datetime.now(timezone.utc)
            first_day = now.replace(day=1, hour=0, minute=0, second=0)
            last_month_end = first_day - timedelta(seconds=1)
            last_month_start = last_month_end.replace(day=1, hour=0, minute=0, second=0)

            treks_conducted = Trek.query.filter(
                Trek.status == 'Completed',
                Trek.end_date >= last_month_start.date(),
                Trek.end_date <= last_month_end.date(),
            ).count()

            users_participated = db.session.query(
                func.count(func.distinct(Booking.user_id))
            ).filter(
                Booking.status == 'Completed',
                Booking.booking_date >= last_month_start,
                Booking.booking_date <= last_month_end,
            ).scalar()

            popular = (
                db.session.query(Trek.name, func.count(Booking.id).label('cnt'))
                .join(Booking)
                .filter(
                    Booking.booking_date >= last_month_start,
                    Booking.booking_date <= last_month_end,
                )
                .group_by(Trek.id)
                .order_by(func.count(Booking.id).desc())
                .limit(5)
                .all()
            )

            popular_html = ''.join(
                f'<tr><td>{p[0]}</td><td>{p[1]}</td></tr>' for p in popular
            )

            month_label = last_month_end.strftime('%B %Y')
            html = f"""
            <html><body>
            <h1>Monthly Trekking Activity Report – {month_label}</h1>
            <table border="1" cellpadding="6" cellspacing="0">
              <tr><th>Metric</th><th>Value</th></tr>
              <tr><td>Treks Conducted</td><td>{treks_conducted}</td></tr>
              <tr><td>Users Participated</td><td>{users_participated}</td></tr>
            </table>
            <h2>Popular Treks</h2>
            <table border="1" cellpadding="6" cellspacing="0">
              <tr><th>Trek Name</th><th>Bookings</th></tr>
              {popular_html}
            </table>
            <p>Generated on {now.strftime('%Y-%m-%d %H:%M UTC')}</p>
            </body></html>
            """

            try:
                msg = Message(
                    subject=f'Monthly Activity Report – {month_label}',
                    recipients=[Config.ADMIN_EMAIL],
                    html=html,
                )
                mail_instance.send(msg)
                return {'status': 'sent', 'month': month_label}
            except Exception as e:
                return {'status': 'error', 'error': str(e)}

    @celery.task(name='jobs.tasks.export_user_bookings_csv', bind=True)
    def export_user_bookings_csv(self, user_id):
        """Async CSV export of a user's booking history."""
        with app.app_context():
            from models import Booking, User
            from config import Config

            user = User.query.get(user_id)
            if not user:
                return {'status': 'error', 'error': 'User not found'}

            bookings = Booking.query.filter_by(user_id=user_id).all()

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

            csv_content = output.getvalue()

            # Email the CSV to the user
            try:
                msg = Message(
                    subject='Your Booking History Export',
                    recipients=[user.email],
                    body='Please find your booking history attached.',
                )
                msg.attach(
                    f'booking_history_{user_id}.csv',
                    'text/csv',
                    csv_content.encode('utf-8'),
                )
                mail_instance.send(msg)
                return {'status': 'sent', 'email': user.email}
            except Exception as e:
                return {'status': 'error', 'error': str(e)}

    return (
        send_daily_reminders,
        send_monthly_report,
        export_user_bookings_csv,
    )
