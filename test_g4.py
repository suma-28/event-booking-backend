
from app import app, db, Booking, BookingHold, EventInventory
import time

client_a = app.test_client()
client_b = app.test_client()

# Create a hold using Customer A
with app.app_context():

    response = client_a.post(
        '/create_hold',
        data={
            'name': 'Customer A',
            'event_id': '1',
            'tickets': '1'
        }
    )

    print("Customer A creates hold:", response.status_code)

    hold = BookingHold.query.filter_by(
        name="Customer A",
        status="active"
    ).order_by(BookingHold.id.desc()).first()

    if hold is None:
        print("G4 TEST FAILED: Hold was not created.")
        raise SystemExit

    token = hold.token
    print("Hold created successfully.")

# Customer B tries to confirm Customer A's hold
response = client_b.post(f'/confirm_hold/{token}')

print("Customer B confirmation:", response.status_code)

if response.status_code != 403:
    print("G4 TEST FAILED: Another customer confirmed the hold.")
    raise SystemExit

print("PASS: Customer B cannot confirm Customer A's hold.")

# Customer A confirms their own hold
response = client_a.post(f'/confirm_hold/{token}')

print("Customer A confirmation:", response.status_code)
print(response.get_data(as_text=True))

if response.status_code != 200:
    print("G4 TEST FAILED: Owner could not confirm the hold.")
    raise SystemExit

with app.app_context():

    booking = Booking.query.filter_by(hold_token=token).first()

    if booking is None:
        print("G4 TEST FAILED: Booking was not created.")
        raise SystemExit

    booking_id = booking.id

# Customer B tries to cancel Customer A's booking
response = client_b.post(f'/cancel/{booking_id}')

print("Customer B cancellation:", response.status_code)

if response.status_code != 403:
    print("G4 TEST FAILED: Another customer cancelled the booking.")
    raise SystemExit

print("PASS: Customer B cannot cancel Customer A's booking.")

# Customer A cancels their own booking
response = client_a.post(f'/cancel/{booking_id}')

print("Customer A cancellation:", response.status_code)

if response.status_code not in (200, 302):
    print("G4 TEST FAILED: Owner could not cancel their booking.")
    raise SystemExit

print("PASS: Customer A can cancel their own booking.")
print("\nG4 OWNERSHIP TEST PASSED!")
