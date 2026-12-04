from app import app, db, BookingHold, EventInventory
import time
import secrets

client = app.test_client()

test_name = "G2_Test_" + secrets.token_hex(4)
event_name = "Music Concert"

with app.app_context():

    # Check the original available seats
    inventory = EventInventory.query.filter_by(event=event_name).first()

    if inventory is None:
        print("ERROR: Music Concert was not found in the database.")
        raise SystemExit

    seats_before = inventory.available_seats
    print("Seats before hold:", seats_before)

    # Create a temporary booking hold
    response = client.post(
        "/create_hold",
        data={
            "name": test_name,
            "event_id": "1",
            "tickets": "1"
        }
    )

    print("Create hold response:", response.status_code)

    if response.status_code != 200:
        print("G2 TEST FAILED: Could not create the hold.")
        raise SystemExit

    # Find the hold we just created
    hold = BookingHold.query.filter_by(name=test_name).first()

    if hold is None:
        print("G2 TEST FAILED: Hold was not found.")
        raise SystemExit

    # Check that one seat was temporarily reserved
    db.session.refresh(inventory)
    seats_during_hold = inventory.available_seats
    print("Seats during hold:", seats_during_hold)

    if seats_during_hold != seats_before - 1:
        print("G2 TEST FAILED: Seat was not reserved correctly.")
        raise SystemExit

    # Move the expiry time into the past
    hold.expires_at = int(time.time()) - 1
    db.session.commit()

    # Send a request to trigger expired-hold processing
    client.get("/")

    # Check whether the hold expired and the seat was released
    db.session.refresh(hold)
    db.session.refresh(inventory)

    print("Hold status:", hold.status)
    print("Seats after expiry:", inventory.available_seats)

    if hold.status == "expired" and inventory.available_seats == seats_before:
        print("\nG2 TEST PASSED!")
        print("The hold expired and the seat was released.")
    else:
        print("\nG2 TEST FAILED!")
        