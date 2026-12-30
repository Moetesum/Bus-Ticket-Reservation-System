# Bus Ticket Reservation System
## Backend Schema and Database Design

**Database:** PostgreSQL 17  
**Backend:** Python Flask REST API  
**Driver:** Psycopg 3  
**Architecture:** Three-tier architecture

## 1. Design goals

- Keep passenger, bus, route, schedule, seat, and booking data relational and normalized.
- Enforce important rules in PostgreSQL as well as in Flask.
- Preserve booking history after cancellation.
- Prevent two active bookings from reserving the same seat for the same schedule.
- Use transactions for multi-step booking and cancellation operations.

## 2. Entity relationship overview

```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : places
    BUSES ||--o{ SEATS : contains
    BUSES ||--o{ SCHEDULES : operates
    ROUTES ||--o{ SCHEDULES : describes
    SCHEDULES ||--o{ BOOKINGS : receives
    BOOKINGS ||--o{ BOOKING_SEATS : records
    SEATS ||--o{ BOOKING_SEATS : appears_in
    BOOKINGS ||--o{ ACTIVE_SEAT_RESERVATIONS : holds
    SCHEDULES ||--o{ ACTIVE_SEAT_RESERVATIONS : has
    SEATS ||--o{ ACTIVE_SEAT_RESERVATIONS : allocates
```

## 3. Tables and responsibilities

| Table | Purpose | Important constraints |
|---|---|---|
| `users` | Passenger and administrator accounts | Unique email; role check |
| `buses` | Bus/operator and registration information | Unique registration number; positive capacity |
| `routes` | Origin and destination | Origin differs from destination |
| `schedules` | A bus operating on a route at a particular time | Arrival after departure; non-negative fare |
| `seats` | Physical seats belonging to a bus | Unique `(bus_id, seat_number)` |
| `bookings` | Booking header and lifecycle | Unique booking reference; valid status |
| `booking_seats` | Historical seats included in a booking | Unique `(booking_id, seat_id)` |
| `active_seat_reservations` | Current allocation of a seat on a schedule | Unique `(schedule_id, seat_id)` |

The `booking_seats` table preserves history. The `active_seat_reservations` table represents current seat allocation. When a booking is cancelled, delete its active reservation rows inside the same transaction, but retain the booking and booking-seat history.

## 4. PostgreSQL schema

The following is a starter schema. Review names and policies with the instructor before treating it as final. It is intended to be saved as `database/schema.sql`.

```sql
CREATE TABLE users (
    user_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'passenger'
        CHECK (role IN ('passenger', 'admin')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE buses (
    bus_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    operator_name VARCHAR(120) NOT NULL,
    registration_number VARCHAR(40) NOT NULL UNIQUE,
    bus_name VARCHAR(120),
    seat_capacity INTEGER NOT NULL CHECK (seat_capacity > 0),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE routes (
    route_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    origin VARCHAR(120) NOT NULL,
    destination VARCHAR(120) NOT NULL,
    distance_km NUMERIC(8, 2)
        CHECK (distance_km IS NULL OR distance_km > 0),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    CHECK (LOWER(origin) <> LOWER(destination)),
    UNIQUE (origin, destination)
);

CREATE TABLE schedules (
    schedule_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    bus_id BIGINT NOT NULL REFERENCES buses(bus_id),
    route_id BIGINT NOT NULL REFERENCES routes(route_id),
    departure_at TIMESTAMPTZ NOT NULL,
    arrival_at TIMESTAMPTZ NOT NULL,
    fare NUMERIC(10, 2) NOT NULL CHECK (fare >= 0),
    status VARCHAR(20) NOT NULL DEFAULT 'scheduled'
        CHECK (status IN ('scheduled', 'cancelled', 'completed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (arrival_at > departure_at)
);

CREATE INDEX idx_schedules_route_departure
    ON schedules(route_id, departure_at)
    WHERE status = 'scheduled';

CREATE INDEX idx_schedules_bus_departure
    ON schedules(bus_id, departure_at);

CREATE TABLE seats (
    seat_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    bus_id BIGINT NOT NULL REFERENCES buses(bus_id),
    seat_number VARCHAR(10) NOT NULL,
    seat_type VARCHAR(20) NOT NULL DEFAULT 'standard'
        CHECK (seat_type IN ('standard', 'premium')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE (bus_id, seat_number),
    UNIQUE (seat_id, bus_id)
);

CREATE TABLE bookings (
    booking_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    booking_reference VARCHAR(24) NOT NULL UNIQUE,
    user_id BIGINT NOT NULL REFERENCES users(user_id),
    schedule_id BIGINT NOT NULL REFERENCES schedules(schedule_id),
    status VARCHAR(20) NOT NULL DEFAULT 'confirmed'
        CHECK (status IN ('confirmed', 'cancelled')),
    total_amount NUMERIC(10, 2) NOT NULL CHECK (total_amount >= 0),
    booked_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    cancelled_at TIMESTAMPTZ
);

CREATE INDEX idx_bookings_user_booked_at
    ON bookings(user_id, booked_at DESC);

CREATE INDEX idx_bookings_schedule_status
    ON bookings(schedule_id, status);

CREATE TABLE booking_seats (
    booking_seat_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    booking_id BIGINT NOT NULL REFERENCES bookings(booking_id),
    schedule_id BIGINT NOT NULL REFERENCES schedules(schedule_id),
    seat_id BIGINT NOT NULL REFERENCES seats(seat_id),
    fare_at_booking NUMERIC(10, 2) NOT NULL
        CHECK (fare_at_booking >= 0),
    UNIQUE (booking_id, seat_id)
);

CREATE INDEX idx_booking_seats_schedule
    ON booking_seats(schedule_id, seat_id);

CREATE TABLE active_seat_reservations (
    reservation_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    schedule_id BIGINT NOT NULL REFERENCES schedules(schedule_id),
    seat_id BIGINT NOT NULL REFERENCES seats(seat_id),
    booking_id BIGINT NOT NULL REFERENCES bookings(booking_id),
    reserved_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (schedule_id, seat_id),
    UNIQUE (booking_id, seat_id)
);

CREATE INDEX idx_active_reservations_booking
    ON active_seat_reservations(booking_id);
```

### Important cross-table validation

The schema above cannot, using ordinary `CHECK` constraints alone, guarantee that a seat belongs to the bus assigned to a schedule or that `booking_seats.schedule_id` matches its booking's schedule. The Flask service must validate these relationships within the booking transaction. For stronger database-level enforcement, add composite foreign keys after reviewing the design.

Also validate that the total number of active seats for a bus does not exceed `seat_capacity`; this can be handled by the admin service or a database trigger.

## 5. Booking transaction

The booking operation must be transactional. A safe implementation outline:

1. Begin transaction.
2. Load and lock the schedule row with `SELECT ... FOR UPDATE`; verify it is scheduled and not departed.
3. Verify every requested seat belongs to the bus assigned to this schedule and is active.
4. Create a booking header.
5. Insert historical `booking_seats` rows.
6. Insert `active_seat_reservations` rows.
7. If a unique constraint violation occurs, rollback and return HTTP `409`.
8. Commit only when all seats have been reserved.

The unique constraint on `(schedule_id, seat_id)` is the final concurrency safeguard. A preliminary availability query alone is not sufficient because two requests can observe the same seat as available at the same time.

## 6. Cancellation transaction

1. Begin transaction and lock the booking row.
2. Verify the signed-in user owns the booking, unless the caller is an authorized administrator.
3. Verify the booking is confirmed and cancellation policy permits cancellation.
4. Update booking status to `cancelled` and set `cancelled_at`.
5. Delete rows from `active_seat_reservations` for that booking.
6. Commit. Keep `booking_seats` as historical records.

## 7. Suggested API resources

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register passenger |
| POST | `/api/auth/login` | Sign in |
| POST | `/api/auth/logout` | Sign out |
| GET | `/api/auth/me` | Current user |
| GET | `/api/schedules` | Search schedules |
| GET | `/api/schedules/{id}` | Schedule detail |
| GET | `/api/schedules/{id}/seats` | Seat map and availability |
| POST | `/api/bookings` | Create booking |
| GET | `/api/bookings/me` | Passenger booking history |
| GET | `/api/bookings/{id}` | Booking detail |
| POST | `/api/bookings/{id}/cancel` | Cancel booking |
| GET/POST | `/api/admin/buses` | List/create buses |
| GET/POST | `/api/admin/routes` | List/create routes |
| GET/POST | `/api/admin/schedules` | List/create schedules |
| GET | `/api/admin/reports/summary` | Basic admin report |

All `/api/admin/*` routes require authenticated administrator authorization.

## 8. API response convention

Success example:

```json
{
  "success": true,
  "data": {
    "booking_reference": "BTR-EXAMPLE"
  }
}
```

Error example:

```json
{
  "success": false,
  "error": {
    "code": "SEAT_UNAVAILABLE",
    "message": "One or more selected seats are no longer available."
  }
}
```

Do not expose SQL statements, database credentials, stack traces, password hashes, or internal server paths in API responses.
