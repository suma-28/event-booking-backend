# Event Booking System

## 1. Project Overview

The Event Booking System is a web-based application developed using Python and Flask. It allows users to view events, check available seats, book tickets, and cancel bookings.

The system also provides an admin dashboard to manage and monitor bookings.

## 2. Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML
- CSS
- JavaScript

## 3. Main Features

- Display available events.
- Show available seats for each event.
- Book event tickets.
- Temporarily hold seats before confirming a booking.
- Automatically expire temporary holds after 10 minutes when the application receives a request.
- Confirm bookings.
- Prevent duplicate booking confirmations.
- View and search bookings.
- Cancel bookings and restore available seats.
- Admin login and dashboard.
- Ownership verification for booking confirmation and cancellation.

## 4. Project Structure

```text
Event_Booking_System/
│
├── app.py
├── check_database.py
├── test_g1.py
├── test_g2.py
├── test_g3.py
├── test_g4.py
│
├── instance/
│   └── bookings.db
│
├── templates/
│   ├── index.html
│   ├── booking.html
│   ├── bookings.html
│   ├── login.html
│   └── admin.html
│
├── static/
│
└── venv/
```

## 5. Installation and Setup

### Step 1: Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 2: Install required packages

```powershell
pip install flask flask-sqlalchemy
```

### Step 3: Run the application

```powershell
python app.py
```

### Step 4: Open the application

Open this address in your browser:

https://event-booking-backend-pdm4.onrender.com/?utm_source=chatgpt.com

## 6. Admin Login

Demo admin credentials:

- Username: admin
- Password: admin123

These credentials are for local project demonstration only.

## 7. Mandatory Evaluation Tests

The project includes four mandatory requirement tests.

| Test | Requirement | Result |
|---|---|---|
| G1 | Prevent overselling | Passed |
| G2 | Temporary hold expiry | Passed |
| G3 | Idempotent confirmation | Passed |
| G4 | Booking ownership verification | Passed |

### G1 – No Overselling

The system uses conditional database updates to prevent users from booking more seats than are available.

### G2 – Hold Expiry

Temporary booking holds expire after 10 minutes. Expired holds release their reserved seats when the application processes a request.

### G3 – Idempotent Confirmation

Repeated confirmation requests for the same hold return the original booking instead of creating duplicate bookings.

### G4 – Ownership Verification

The system checks browser-session ownership before allowing customers to confirm or cancel bookings.

## 8. Testing Commands

Run the following commands from the project folder:

```powershell
python test_g1.py
python test_g2.py
python test_g3.py
python test_g4.py
```

The four mandatory tests have passed during project testing.

## 9. Database

The project uses SQLite to store booking information, temporary holds, cancelled bookings, and event seat inventory.

Database location:

`instance/bookings.db`

## 10. Future Enhancements

- Customer registration and login.
- Online payment integration.
- Email booking confirmations.
- QR-code tickets.
- Deployment to a production server.
- Improved admin security.

## 11. Conclusion

The Event Booking System provides a simple way to manage event ticket bookings. It includes seat availability management, temporary seat holds, duplicate confirmation prevention, booking cancellation, and ownership verification.

The project demonstrates the use of Python, Flask, SQLite, and database transaction techniques to build a functional web application.
