
from concurrent.futures import ThreadPoolExecutor

from app import app, db, Booking, EventInventory

TEST_NAMES = [
    "G1_TEST_CUSTOMER_A",
    "G1_TEST_CUSTOMER_B"
]

original_available = None

try:
    # Temporarily leave only one seat available
    with app.app_context():
        inventory = EventInventory.query.filter_by(
            event="Music Concert"
        ).first()

        if inventory is None:
            raise Exception("Music Concert inventory not found")

        original_available = inventory.available_seats

        inventory.available_seats = 1
        db.session.commit()

    # Send two booking requests simultaneously
    def make_booking(name):
        with app.test_client() as client:
            response = client.post(
                "/book",
                data={
                    "name": name,
                    "event_id": "1",
                    "tickets": "1"
                }
            )

            return response.status_code, response.get_data(as_text=True)

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(make_booking, name)
            for name in TEST_NAMES
        ]

        results = [future.result() for future in futures]

    print("\nBooking request results:")

    for status, page in results:
        if "Booking Successfully Completed!" in page:
            print("BOOKING ACCEPTED")
        elif "Not enough seats available!" in page:
            print("BOOKING REJECTED - No seats available")
        else:
            print("Unexpected response:", status)

    # Check how many test bookings were created
    with app.app_context():
        count = Booking.query.filter(
            Booking.name.in_(TEST_NAMES)
        ).count()

        print("\nTemporary bookings created:", count)

        if count == 1:
            print("G1 TEST PASSED!")
        else:
            print("G1 TEST NEEDS INVESTIGATION")

finally:
    # Remove test bookings and restore original inventory
    if original_available is not None:
        with app.app_context():
            Booking.query.filter(
                Booking.name.in_(TEST_NAMES)
            ).delete(synchronize_session=False)

            inventory = EventInventory.query.filter_by(
                event="Music Concert"
            ).first()

            inventory.available_seats = original_available
            db.session.commit()

        print("\nTemporary test data removed.")
        print("Original seat count restored.")
