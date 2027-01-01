# Bus Ticket Reservation System

PnDC course project: a bus booking website with a sequential vs parallel benchmark.

## Technology
Flask, PostgreSQL, HTML/CSS/JavaScript with Bootstrap 5, Python multiprocessing.

## Setup
Run all commands from the project folder.

1. `python3 -m venv .venv`
2. `.venv/bin/python -m pip install -r backend/requirements.txt pytest`
3. Create a PostgreSQL user `bus_app` and database `bus_ticket_reservation` owned by it.
4. Copy `.env.example` to `.env`, set the database password and add a long random `SECRET_KEY`.
5. `psql -h 127.0.0.1 -U bus_app -d bus_ticket_reservation -1 -f database/schema.sql`
6. `psql -h 127.0.0.1 -U bus_app -d bus_ticket_reservation -f database/seed.sql`
7. `.venv/bin/python backend/run.py` and open http://127.0.0.1:5000

To make an admin, register on the site and then run:

    sudo -u postgres psql -d bus_ticket_reservation -c "UPDATE users SET role='admin' WHERE email='you@example.com';"

## Features
- Register, sign in, search trips, choose seats, book and cancel
- Admin: buses, routes, schedules and reports
- One database transaction and a unique constraint prevent double booking

## Tests
Create the test database once. The tests erase it on every run.

    sudo -u postgres createdb -O bus_app bus_test
    .venv/bin/python -m pytest tests

## Benchmark
    .venv/bin/python benchmark/benchmark.py

Results are saved to `benchmark/results.csv`. Small datasets run slower in parallel
because of process communication; the gain appears on large datasets.

## Limitations
Development server only; no online payment.
