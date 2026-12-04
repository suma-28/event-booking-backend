
from app import app, db, Booking, CancelledBooking

with app.app_context():
    print("Database connection successful!")

    print("\nActive bookings:")
    all_bookings = Booking.query.all()

    for booking in all_bookings:
        print(
            booking.id,
            booking.name,
            booking.event,
            booking.tickets
        )

    print("\nCancelled bookings:")
    cancelled = CancelledBooking.query.all()

    for booking in cancelled:
        print(
            booking.id,
            booking.name,
            booking.event,
            booking.tickets
        )

    print("\nDatabase check completed!")
