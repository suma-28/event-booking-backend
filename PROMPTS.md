# AI Prompts and Development Log

## Project Name
Event Booking System

## AI Usage Disclosure
I used ChatGPT as a learning and development assistant while building this Flask-based Event Booking System. I reviewed the suggested code, ran it locally, tested the booking process, identified problems, and requested corrections when the results did not match the expected behaviour.

## Development Log

### 1. 2 December 2026 – Project Planning and Booking Flow
**Prompt used:** Help me build an Event Booking System using Python Flask, SQLite, HTML, and CSS.

**How I used the response:** I used the guidance to understand the project structure and implement event listing and ticket booking.

**My contribution:** I created and tested the project files and checked the booking flow.

**Related code snapshot:** [GitHub commit – Event Booking System](https://github.com/suma-28/event-booking-backend/commit/787a45c573e6cecc010aae6c78444216f6edde3b)

### 2. 3 December 2026 – Temporary Holds and Countdown
**Prompt used:** Help me implement a 10-minute temporary ticket hold and automatically release expired seats.

**Problem identified:** The countdown initially remained at 10:00 instead of decreasing.

**What I did:** I tested the page, reported the issue, updated the countdown implementation, and checked that the timer decreased and stopped after confirmation.

**Related code snapshot:** [GitHub commit – Event Booking System](https://github.com/suma-28/event-booking-backend/commit/787a45c573e6cecc010aae6c78444216f6edde3b)

### 3. 3 December 2026 – Concurrency and Overselling Prevention
**Prompt used:** Help me prevent two customers from booking more tickets than the available event capacity.

**What I learned:** Checking available seats and updating inventory must be handled safely to prevent overselling.

**What I did:** I tested the inventory update logic and ran the G1 overselling test.

**Result:** The G1 backend test passed.

**Related code snapshot:** [GitHub commit – Event Booking System](https://github.com/suma-28/event-booking-backend/commit/787a45c573e6cecc010aae6c78444216f6edde3b)

### 4. 3 December 2026 – Idempotency and Authorization
**Prompts used:**
- Help me prevent duplicate booking confirmations.
- Ensure customers can only confirm or cancel their own bookings.
- Help me implement temporary hold expiry and safe seat release.

**What I learned:** Duplicate requests must not create duplicate bookings, and customers must not be allowed to manage another customer's booking.

**What I did:** I tested duplicate confirmation, hold expiry, and booking ownership using the backend tests.

**Result:** G2, G3, and G4 passed.

**Related code snapshot:** [GitHub commit – Event Booking System](https://github.com/suma-28/event-booking-backend/commit/787a45c573e6cecc010aae6c78444216f6edde3b)

### 5. 4 December 2026 – Deployment
**Prompt used:** Help me prepare my Flask application for deployment using Gunicorn and Render.

**Problem identified:** The application needed a production WSGI server instead of Flask's local development server.

**What I did:** I added Gunicorn to requirements.txt, pushed the change to GitHub, connected the repository to Render, and deployed the application.

**Result:** The deployed website opened successfully. I tested ticket holding, booking confirmation, and the admin dashboard.

**Related commit:** [Add Gunicorn for deployment](https://github.com/suma-28/event-booking-backend/commit/5c707e7e578e5ec4c7fba73842dbaf6dc0559a9d)

## Testing Summary
- G1: Prevent overselling – Passed
- G2: Temporary hold expiry – Passed
- G3: Duplicate confirmation prevention – Passed
- G4: Booking ownership verification – Passed
- Customer ticket hold and confirmation – Tested on deployed website
- Admin dashboard booking visibility – Tested on deployed website

## Reflection
AI suggestions were not always correct on the first attempt. For example, the countdown initially did not decrease, and I had to test the page and request corrections. I learned that generated code must be checked by running the application and testing real user actions. I used AI as assistance, but I verified the important functionality through my own testing.