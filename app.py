
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint, update
import time
import secrets

app = Flask(__name__)

# Security settings
app.secret_key = 'event_booking_secret_key_123'

# Admin login details for project testing
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bookings.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'connect_args': {'timeout': 30}
}

db = SQLAlchemy(app)

EVENT_CAPACITY = 50

events = [
    {"id": 1, "name": "Music Concert", "price": 500},
    {"id": 2, "name": "Tech Conference", "price": 1000},
    {"id": 3, "name": "Sports Event", "price": 300}
]


# Get or create the browser session owner ID
def get_owner_id():

    if 'owner_id' not in session:
        session['owner_id'] = secrets.token_urlsafe(32)

    return session['owner_id']


# Active bookings table
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    event = db.Column(db.String(100), nullable=False)
    tickets = db.Column(db.Integer, nullable=False)

    # G3: Idempotency protection
    idempotency_key = db.Column(
        db.String(100), unique=True, nullable=True
    )

    hold_token = db.Column(
        db.String(100), unique=True, nullable=True
    )

    # G4: Booking ownership
    owner_id = db.Column(db.String(100), nullable=True)


# Cancelled bookings table
class CancelledBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    event = db.Column(db.String(100), nullable=False)
    tickets = db.Column(db.Integer, nullable=False)


# Temporary booking holds
class BookingHold(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    token = db.Column(
        db.String(100), unique=True, nullable=False
    )

    name = db.Column(db.String(100), nullable=False)
    event = db.Column(db.String(100), nullable=False)
    tickets = db.Column(db.Integer, nullable=False)
    expires_at = db.Column(db.Integer, nullable=False)

    status = db.Column(
        db.String(20), nullable=False, default="active"
    )

    # G4: Hold ownership
    owner_id = db.Column(db.String(100), nullable=True)


# Event inventory table
class EventInventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    event = db.Column(
        db.String(100), unique=True, nullable=False
    )

    capacity = db.Column(db.Integer, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        CheckConstraint(
            "available_seats >= 0 AND available_seats <= capacity",
            name="check_available_seats"
        ),
    )


# Release seats from expired holds
def expire_holds():

    current_time = int(time.time())

    expired_holds = BookingHold.query.filter(
        BookingHold.status == "active",
        BookingHold.expires_at <= current_time
    ).all()

    for hold in expired_holds:

        result = db.session.execute(
            update(BookingHold)
            .where(
                BookingHold.id == hold.id,
                BookingHold.status == "active",
                BookingHold.expires_at <= current_time
            )
            .values(status="expired")
        )

        if result.rowcount == 1:

            inventory_result = db.session.execute(
                update(EventInventory)
                .where(
                    EventInventory.event == hold.event,
                    EventInventory.available_seats + hold.tickets
                    <= EventInventory.capacity
                )
                .values(
                    available_seats=(
                        EventInventory.available_seats + hold.tickets
                    )
                )
            )

            if inventory_result.rowcount != 1:
                db.session.rollback()
                app.logger.error(
                    "Could not restore seats for expired hold %s",
                    hold.id
                )
                return

    db.session.commit()


@app.before_request
def check_expired_holds():
    expire_holds()


# Get available seats
def get_available_seats(event_name):

    inventory = EventInventory.query.filter_by(
        event=event_name
    ).first()

    if inventory is None:
        return 0

    return inventory.available_seats


# Home page
@app.route('/')
def home():

    for event in events:
        event["available_seats"] = get_available_seats(
            event["name"]
        )

    return render_template('index.html', events=events)


# Booking page
@app.route('/booking/<int:event_id>')
def booking(event_id):

    event = next(
        (e for e in events if e["id"] == event_id),
        None
    )

    if event is None:
        return "Event not found", 404

    return render_template(
        'booking.html',
        event=event,
        available_seats=get_available_seats(event["name"]),
        error=None,
        message=None
    )


# Create temporary seat hold
@app.route('/create_hold', methods=['POST'])
def create_hold():

    name = request.form.get('name', '').strip()
    event_id = request.form.get('event_id')
    tickets = request.form.get('tickets')

    if not name or not event_id or not tickets:
        return "Please fill all details", 400

    try:
        event_id = int(event_id)
        tickets = int(tickets)
    except ValueError:
        return "Invalid booking details", 400

    event = next(
        (e for e in events if e["id"] == event_id),
        None
    )

    if event is None:
        return "Event not found", 404

    if tickets <= 0:
        return "Invalid ticket quantity", 400

    # G4: Identify this browser session
    owner_id = get_owner_id()

    try:
        result = db.session.execute(
            update(EventInventory)
            .where(
                EventInventory.event == event["name"],
                EventInventory.available_seats >= tickets
            )
            .values(
                available_seats=EventInventory.available_seats - tickets
            )
        )

        if result.rowcount != 1:
            db.session.rollback()
            return "Not enough seats available!", 400

        hold = BookingHold(
            token=secrets.token_urlsafe(32),
            name=name,
            event=event["name"],
            tickets=tickets,
            expires_at=int(time.time()) + 600,
            status="active",
            owner_id=owner_id
        )

        db.session.add(hold)
        db.session.commit()

        return render_template(
            'booking.html',
            event=event,
            available_seats=get_available_seats(event["name"]),
            error=None,
            message=None,
            hold=hold
        )

    except Exception:
        db.session.rollback()
        app.logger.exception("Hold creation failed")
        return "Unable to create hold.", 500


# Check an existing hold when the Hold button is clicked again
@app.route('/check_hold/<token>', methods=['POST'])
def check_hold(token):

    hold = BookingHold.query.filter_by(token=token).first()

    if hold is None:
        return "Hold not found.", 404

    # G4: Only the owner can check this hold
    owner_id = session.get('owner_id')

    if not owner_id or hold.owner_id != owner_id:
        return "You are not authorized to access this hold.", 403

    if hold.status != "active":
        return "Your hold has expired or is no longer active.", 400

    if hold.expires_at <= int(time.time()):
        expire_holds()
        return "Your hold has expired. Please book again.", 400

    return (
        "Your seats are already held. "
        "You have 10 minutes to confirm."
    ), 200


# G3 + G4: Idempotent confirmation with ownership check
@app.route("/confirm_hold/<token>", methods=["POST"])
def confirm_hold(token):

    current_time = int(time.time())

    hold = BookingHold.query.filter_by(token=token).first()

    if not hold:
        return "Invalid hold token.", 404

    # G4: Only the browser session that created the hold can confirm it
    owner_id = session.get('owner_id')

    if not owner_id or hold.owner_id != owner_id:
        return "You are not authorized to confirm this hold.", 403

    idempotency_key = (
        request.form.get("idempotency_key")
        or request.headers.get("Idempotency-Key")
        or f"hold:{token}"
    ).strip()

    if not idempotency_key or len(idempotency_key) > 100:
        return "Invalid idempotency key.", 400

    existing_booking = Booking.query.filter_by(
        idempotency_key=idempotency_key
    ).first()

    if existing_booking:

        if existing_booking.hold_token != token:
            return "This idempotency key belongs to another booking.", 409

        return (
            f"Booking already confirmed! "
            f"Original booking ID: {existing_booking.id}"
        )

    existing_hold_booking = Booking.query.filter_by(
        hold_token=token
    ).first()

    if existing_hold_booking:
        return (
            f"Booking already confirmed! "
            f"Original booking ID: {existing_hold_booking.id}"
        )

    if hold.status != "active":
        return "This hold is no longer active.", 400

    if hold.expires_at <= current_time:
        expire_holds()
        return "Your hold has expired. Please book again.", 400

    try:

        result = db.session.execute(
            update(BookingHold)
            .where(
                BookingHold.id == hold.id,
                BookingHold.status == "active",
                BookingHold.expires_at > current_time,
                BookingHold.owner_id == owner_id
            )
            .values(status="confirmed")
        )

        if result.rowcount != 1:
            db.session.rollback()

            existing_booking = Booking.query.filter_by(
                hold_token=token
            ).first()

            if existing_booking:
                if existing_booking.owner_id != owner_id:
                    return "You are not authorized.", 403

                return (
                    f"Booking already confirmed! "
                    f"Original booking ID: {existing_booking.id}"
                )

            return "Hold already confirmed or expired.", 400

        new_booking = Booking(
            name=hold.name,
            event=hold.event,
            tickets=hold.tickets,
            idempotency_key=idempotency_key,
            hold_token=token,
            owner_id=owner_id
        )

        db.session.add(new_booking)
        db.session.commit()

        return (
            f"Booking confirmed successfully! "
            f"Booking ID: {new_booking.id}"
        )

    except Exception:

        db.session.rollback()

        existing_booking = Booking.query.filter_by(
            idempotency_key=idempotency_key
        ).first()

        if existing_booking and existing_booking.hold_token == token:
            if existing_booking.owner_id != owner_id:
                return "You are not authorized.", 403

            return (
                f"Booking already confirmed! "
                f"Original booking ID: {existing_booking.id}"
            )

        existing_hold_booking = Booking.query.filter_by(
            hold_token=token
        ).first()

        if existing_hold_booking:
            if existing_hold_booking.owner_id != owner_id:
                return "You are not authorized.", 403

            return (
                f"Booking already confirmed! "
                f"Original booking ID: {existing_hold_booking.id}"
            )

        app.logger.exception("Booking confirmation failed")
        return "Booking confirmation failed.", 500


# Direct booking with atomic inventory update
@app.route('/book', methods=['POST'])
def book():

    name = request.form.get('name', '').strip()
    event_id = request.form.get('event_id')
    tickets = request.form.get('tickets')

    if not name or not event_id or not tickets:
        return "Please fill all details", 400

    try:
        event_id = int(event_id)
        tickets = int(tickets)
    except ValueError:
        return "Invalid booking details", 400

    event = next(
        (e for e in events if e["id"] == event_id),
        None
    )

    if event is None:
        return "Event not found", 404

    if tickets <= 0:
        return "Enter a valid ticket number", 400

    owner_id = get_owner_id()

    try:
        result = db.session.execute(
            update(EventInventory)
            .where(
                EventInventory.event == event["name"],
                EventInventory.available_seats >= tickets
            )
            .values(
                available_seats=EventInventory.available_seats - tickets
            )
        )

        if result.rowcount != 1:
            db.session.rollback()

            return render_template(
                'booking.html',
                event=event,
                available_seats=get_available_seats(event["name"]),
                error="Not enough seats available!",
                message=None
            )

        new_booking = Booking(
            name=name,
            event=event["name"],
            tickets=tickets,
            owner_id=owner_id
        )

        db.session.add(new_booking)
        db.session.commit()

    except Exception:
        db.session.rollback()
        app.logger.exception("Booking failed")
        return "Booking could not be completed. Please try again.", 500

    return render_template(
        'booking.html',
        event=event,
        available_seats=get_available_seats(event["name"]),
        error=None,
        message="Booking Successfully Completed!"
    )


# View bookings and search
@app.route('/bookings')
def bookings():

    search = request.args.get('search', '').strip()

    if search:
        query = Booking.query.filter(
            db.or_(
                Booking.name.ilike(f'%{search}%'),
                Booking.event.ilike(f'%{search}%'),
                Booking.id == int(search) if search.isdigit()
                else db.false()
            )
        )
    else:
        query = Booking.query

    all_bookings = query.all()

    return render_template(
        'bookings.html',
        bookings=all_bookings,
        search=search
    )


# G4: Cancel only the owner's booking (or admin cancellation)
@app.route('/cancel/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):

    try:
        booking = db.session.get(Booking, booking_id)

        if booking is None:
            return "Booking not found", 404

        owner_id = session.get('owner_id')
        is_admin = session.get('admin_logged_in', False)

        if not is_admin:
            if not owner_id or booking.owner_id != owner_id:
                return "You are not authorized to cancel this booking.", 403

        result = db.session.execute(
            update(EventInventory)
            .where(
                EventInventory.event == booking.event,
                EventInventory.available_seats + booking.tickets
                <= EventInventory.capacity
            )
            .values(
                available_seats=(
                    EventInventory.available_seats + booking.tickets
                )
            )
        )

        if result.rowcount != 1:
            db.session.rollback()
            return "Could not restore event inventory.", 500

        cancelled = CancelledBooking(
            name=booking.name,
            event=booking.event,
            tickets=booking.tickets
        )

        db.session.add(cancelled)
        db.session.delete(booking)
        db.session.commit()

    except Exception:
        db.session.rollback()
        app.logger.exception("Cancellation failed")
        return "Cancellation could not be completed.", 500

    return redirect(url_for('bookings'))


# Admin login
@app.route('/login', methods=['GET', 'POST'])
def login():

    if session.get('admin_logged_in'):
        return redirect(url_for('admin'))

    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin'))

        return render_template(
            'login.html',
            error="Invalid username or password!"
        )

    return render_template('login.html')


# Admin logout
@app.route('/logout')
def logout():

    session.pop('admin_logged_in', None)
    return redirect(url_for('login'))


# Admin dashboard
@app.route('/admin')
def admin():

    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))

    all_bookings = Booking.query.all()
    cancelled_bookings = CancelledBooking.query.all()

    confirmed_bookings = len(all_bookings)
    cancelled_count = len(cancelled_bookings)
    total_bookings = confirmed_bookings + cancelled_count

    total_tickets = sum(
        booking.tickets for booking in all_bookings
    )

    total_revenue = sum(
        booking.tickets * next(
            (e["price"] for e in events if e["name"] == booking.event),
            0
        )
        for booking in all_bookings
    )

    event_details = []

    for event in events:

        tickets_sold = sum(
            booking.tickets
            for booking in all_bookings
            if booking.event == event["name"]
        )

        revenue = tickets_sold * event["price"]

        event_details.append({
            "name": event["name"],
            "tickets_sold": tickets_sold,
            "available_seats": get_available_seats(event["name"]),
            "revenue": revenue
        })

    return render_template(
        'admin.html',
        total_bookings=total_bookings,
        confirmed_bookings=confirmed_bookings,
        cancelled_count=cancelled_count,
        total_tickets=total_tickets,
        total_revenue=total_revenue,
        total_events=len(events),
        event_details=event_details
    )


# Create tables and initialize inventory
with app.app_context():

    db.create_all()

    for event in events:

        inventory = EventInventory.query.filter_by(
            event=event["name"]
        ).first()

        if inventory is None:

            booked_tickets = db.session.query(
                db.func.coalesce(
                    db.func.sum(Booking.tickets), 0
                )
            ).filter_by(event=event["name"]).scalar()

            available = EVENT_CAPACITY - booked_tickets

            if available < 0:
                raise ValueError(
                    f"Existing bookings exceed capacity for {event['name']}"
                )

            inventory = EventInventory(
                event=event["name"],
                capacity=EVENT_CAPACITY,
                available_seats=available
            )

            db.session.add(inventory)

    db.session.commit()


if __name__ == '__main__':
    app.run(debug=True)
