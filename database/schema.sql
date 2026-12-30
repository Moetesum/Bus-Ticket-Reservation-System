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
CREATE UNIQUE INDEX idx_users_email_lower ON users (LOWER(email));
