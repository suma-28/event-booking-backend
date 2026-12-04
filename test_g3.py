
from app import app, db, Booking, BookingHold
import time
import secrets

client = app.test_client()

with app.app_context():

    test_name = "G3_Test_" + secrets.token_hex(4)

    # Create a temporary hold
    response = client.post("/create_hold", data={
        "name": test_name,
        "event_id": "1",
        "tickets": "1"
    })

    print("Create hold response:", response.status_code)

    hold = BookingHold.query.filter_by(name=test_name).first()

    if hold is None:
        print("FAIL: Hold was not created.")
        raise SystemExit

    token = hold.token

    # First confirmation
    first_response = client.post(f"/confirm_hold/{token}")
    print("First confirmation:", first_response.status_code)
    print(first_response.get_data(as_text=True))

    # Second confirmation using the same token
    second_response = client.post(f"/confirm_hold/{token}")
    print("Second confirmation:", second_response.status_code)
    print(second_response.get_data(as_text=True))

    # Check the database
    bookings = Booking.query.filter_by(hold_token=token).all()

    print("Bookings created:", len(bookings))

    if len(bookings) == 1:
        print("\nG3 TEST PASSED!")
        print("Repeated confirmation created only one booking.")

        # Clean up test booking and restore its seat
        booking = bookings[0]
        db.session.delete(booking)
        db.session.commit()

        from app import EventInventory
        inventory = EventInventory.query.filter_by(
            event=hold.event
        ).first()

        if inventory:
            inventory.available_seats += hold.tickets

        db.session.delete(hold)
        db.session.commit()

        print("Temporary test data removed.")
    else:
        print("\nG3 TEST FAILED!")
