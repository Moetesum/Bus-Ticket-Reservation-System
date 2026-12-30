# Bus Ticket Reservation System
## Application Flow (AppFlow)

**Project type:** Academic project for Parallel and Distributed Computing (PnDC)  
**Architecture:** Three-tier architecture  
**Stack:** HTML5, CSS3, JavaScript, Bootstrap 5, Python Flask REST API, PostgreSQL

## 1. Purpose

This document describes how passengers and administrators move through the Bus Ticket Reservation System (BTRS), including the main screens, decisions, API interactions, and booking lifecycle.

## 2. User roles

| Role | Main permissions |
|---|---|
| Visitor | View public routes and search available trips; register or sign in |
| Passenger | Manage own profile, search trips, view seats, create bookings, view booking history, cancel eligible bookings |
| Administrator | Manage buses, routes, schedules, seat inventory, and view operational reports |

Authorization must be enforced by the Flask backend. Hiding a button in the browser is not a security control.

## 3. High-level application flow

```mermaid
flowchart TD
    A[Open application] --> B{Signed in?}
    B -- No --> C[Home / Search]
    B -- Yes --> D[Passenger dashboard]
    C --> E[Enter origin, destination and travel date]
    E --> F[Search schedules]
    F --> G{Trips found?}
    G -- No --> H[Show no-results message]
    G -- Yes --> I[Display trip results]
    I --> J[Select trip]
    J --> K[View seat map and availability]
    K --> L[Select available seats]
    L --> M{Signed in?}
    M -- No --> N[Sign in / Register]
    N --> K
    M -- Yes --> O[Review booking]
    O --> P[Confirm booking]
    P --> Q[Backend validates and reserves seats in transaction]
    Q --> R{Reservation successful?}
    R -- No --> S[Show seat conflict and refresh availability]
    R -- Yes --> T[Show booking confirmation]
    T --> U[My bookings]
```

## 4. Passenger journeys

### 4.1 Registration and sign-in

1. Visitor opens the application.
2. Visitor selects **Register** and enters name, email, and password.
3. Frontend validates required fields for usability.
4. Backend validates input again, checks email uniqueness, hashes the password, and creates the passenger account.
5. Passenger signs in using email and password.
6. Backend verifies the password hash and establishes an authenticated session or token according to the authentication implementation.
7. Protected passenger pages become available.

**Security:** Never store plaintext passwords. Use a maintained password-hashing library such as Werkzeug's password hashing utilities. Do not return password hashes in API responses.

### 4.2 Search and trip selection

1. Passenger enters origin, destination, and travel date.
2. Frontend sends query parameters to `GET /api/schedules`.
3. Backend validates the date and search fields, queries active schedules, and returns matching trips.
4. Passenger compares departure, arrival, fare, bus/operator, and remaining seats.
5. Passenger selects a trip.
6. Frontend requests the trip's seat map from `GET /api/schedules/{schedule_id}/seats`.

### 4.3 Seat selection and booking

1. Frontend displays seats as available, unavailable, or selected.
2. Passenger selects one or more available seats.
3. Frontend sends the selected seat IDs to `POST /api/bookings`.
4. Backend verifies authentication, schedule status, seat ownership by the bus, duplicate seat IDs, and seat availability.
5. Backend starts a database transaction and locks the relevant seat/schedule rows as appropriate.
6. Backend creates the booking, booking-seat history rows, and active seat reservation rows.
7. Database uniqueness constraints provide a final protection against concurrent duplicate reservations.
8. If any seat is no longer available, the transaction rolls back and the API returns a conflict response.
9. On success, the API returns the booking reference, trip details, seats, and total amount.

The server calculates the total fare. Never trust a fare or total amount sent by the browser.

### 4.4 Booking history and cancellation

1. Passenger opens **My Bookings**.
2. Frontend calls `GET /api/bookings/me`.
3. Passenger opens a booking to see its details.
4. If cancellation is allowed by the project policy, passenger requests cancellation.
5. Backend verifies that the booking belongs to the signed-in passenger and is eligible for cancellation.
6. In one transaction, backend marks the booking cancelled and releases its active seat reservations.
7. Booking and booking-seat history remain available for audit/history purposes.
8. Frontend refreshes the booking and seat availability views.

Cancellation rules (for example, a cutoff before departure or refund percentage) must be confirmed with the instructor or project supervisor before implementation. Until then, use a simple configurable rule and document it.

## 5. Administrator journeys

### 5.1 Bus and seat inventory

1. Administrator signs in.
2. Backend checks the administrator role.
3. Administrator creates or updates a bus.
4. Administrator defines the bus seat inventory.
5. Backend validates unique registration number and unique seat number per bus.

### 5.2 Routes and schedules

1. Administrator creates a route with origin and destination.
2. Administrator creates a schedule by selecting a bus and route.
3. Administrator enters departure time, arrival time, and fare.
4. Backend validates that arrival is after departure, fare is non-negative, and the bus is active.
5. Schedule becomes available for passenger search when its status is active.

### 5.3 Reports

Administrator opens reports. The backend returns summarized counts and booking totals. Any computationally intensive schedule-search benchmark is kept separate from transactional booking logic.

## 6. Main screens

| Screen | Visitor | Passenger | Administrator |
|---|---:|---:|---:|
| Home / trip search | Yes | Yes | Yes |
| Register | Yes | No | No |
| Sign in | Yes | Yes | Yes |
| Search results | Yes | Yes | Optional |
| Seat selection | After selecting trip | Yes | Optional |
| Booking confirmation | No | Yes | No |
| My bookings | No | Yes | No |
| Admin dashboard | No | No | Yes |
| Manage buses / routes / schedules | No | No | Yes |
| Reports | No | No | Yes |

## 7. Error and edge-case flows

- No schedules found: show a helpful empty state and allow the search to be changed.
- Seat taken by another passenger during checkout: return HTTP `409 Conflict`, refresh the seat map, and ask the passenger to select again.
- Invalid or expired authentication: return `401 Unauthorized`.
- Authenticated user lacks role permission: return `403 Forbidden`.
- Invalid input: return `400 Bad Request` or `422 Unprocessable Content` consistently.
- Unknown resource: return `404 Not Found`.
- Unexpected server/database failure: rollback the transaction, log a safe diagnostic on the server, and return a generic `500` response.
- Repeated booking submission: use an idempotency strategy if time permits; at minimum prevent duplicate active seat reservations with database constraints.

## 8. Flow completion criteria

The flow is considered implemented when a passenger can register, sign in, search, view seats, reserve seats, view booking history, and cancel an eligible booking, while an administrator can manage the required inventory and schedules. Concurrent attempts to reserve the same seat must not result in two active reservations.
