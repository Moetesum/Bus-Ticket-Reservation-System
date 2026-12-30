# Bus Ticket Reservation System
## Technical Requirements and Project Plan (TRP)
**Working expansion:** The acronym “TRP” was not defined in the supplied project details. This document uses “Technical Requirements and Project Plan” as a provisional expansion. Confirm the required expansion with the instructor before formal submission.

## 1. Project summary

Build a web-based Bus Ticket Reservation System for the PnDC course using a three-tier architecture. Passengers search schedules, view seat availability, reserve seats, and manage bookings. Administrators manage buses, routes, schedules, and reports. A separate experiment compares sequential and parallel schedule-processing performance.

## 2. Technical requirements

### 2.1 Hardware and software

| Item | Requirement |
|---|---|
| Development OS | Linux (current development environment: Debian 13) |
| Runtime | Python 3 |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5 |
| Backend | Flask REST API |
| Database | PostgreSQL 17 |
| Python database driver | Psycopg 3 |
| Environment variables | python-dotenv |
| Testing | pytest and PostgreSQL test database |
| Version control | Git |
| Browser | Current Firefox or Chromium-based browser |

Hardware needs are modest for the application prototype. Performance results depend on CPU core count, memory, dataset size, process overhead, and the chosen parallel framework. Record the test machine's CPU and logical-core count in the final report.

### 2.2 Architecture requirements

1. Frontend must communicate with the backend through documented API endpoints.
2. Frontend must not connect directly to PostgreSQL.
3. Backend must validate all input and enforce authorization.
4. Database must enforce relational constraints and unique active seat allocation.
5. Booking and cancellation must use transactions.
6. Parallel benchmark code must be isolated from live booking transactions.

### 2.3 Core database entities

`users`, `buses`, `routes`, `schedules`, `seats`, `bookings`, `booking_seats`, and `active_seat_reservations`.

See `Backend-Schema.md` for the proposed schema and transaction rules.

### 2.4 Security requirements

- Hash passwords using a maintained password-hashing implementation.
- Do not store or commit credentials in source code.
- Use role-based authorization on protected API endpoints.
- Validate and normalize user input.
- Use parameterized SQL queries.
- Do not return internal errors, credentials, or password hashes to the frontend.
- Restrict CORS to the frontend origin when deployed.

## 3. Parallel-computing requirements

The benchmark should use a deterministic workload such as filtering and sorting schedule records. Both implementations must receive equivalent input and produce equivalent output.

Candidate dataset sizes: 1,000, 5,000, and 10,000 records. Run multiple repetitions and record:
- dataset size;
- sequential elapsed time;
- parallel elapsed time;
- number of workers/processors;
- speedup;
- efficiency;
- CPU and software environment.

\[
S = \frac{T_s}{T_p}
\qquad
E = \frac{S}{N}\times 100\%
\]

The instructor indicated MPI/OpenMP as preferred options and also indicated that a three-tier API/frontend application can be acceptable. Confirm the required parallel implementation. Python multiprocessing is a distinct approach and must not be presented as MPI/OpenMP. If MPI is mandatory, discuss `mpi4py` with the instructor before adopting it.

## 4. Team responsibilities

| Member | Responsibility |
|---|---|
| Sufian Ahmed | Backend and API development |
| Muhammad Moetesum (15338) | Frontend development |
| Afnan Mohammad | Database design and integration |

Student IDs for Sufian Ahmed and Afnan Mohammad were not provided in the project details and should be filled in from official records.

All members should review API contracts, schema changes, and integration tests together.

## 5. Proposed milestones

| Milestone | Deliverable |
|---|---|
| M1: Requirements and design | Approved PRD, AppFlow, UI/UX brief, ER model |
| M2: Environment setup | Flask environment and verified PostgreSQL connection |
| M3: Database foundation | SQL schema, constraints, seed data |
| M4: Backend core | Authentication, schedules, seat availability |
| M5: Booking operations | Transaction-safe booking, history, cancellation |
| M6: Frontend | Passenger and admin screens connected to API |
| M7: Parallel experiment | Sequential and parallel implementations and measurements |
| M8: QA and delivery | Test results, final report, demo, source code |

Dates should be assigned after the course submission deadline and team availability are confirmed.

## 6. Testing and acceptance

- Verify database connection from the Flask environment.
- Verify schema creation on a clean development/test database.
- Test valid and invalid registration/login.
- Test schedule search and seat availability.
- Test booking and cancellation transactions.
- Test concurrent attempts for one seat.
- Test role-based access restrictions.
- Test frontend loading, success, empty, and error states.
- Verify sequential and parallel benchmark outputs are equivalent.

## 7. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Incorrect environment/password configuration | Test direct `psql` login and Psycopg connection separately; keep secrets out of logs |
| Duplicate seat reservations | Database uniqueness constraint plus transactional booking logic |
| Scope expansion | Keep payment, live tracking, and notifications outside initial scope |
| Integration delays | Agree API contracts and database naming early |
| Parallel overhead makes parallel version slower | Use multiple input sizes, repeat measurements, and report honestly |
| Course technology mismatch | Obtain instructor confirmation for the parallel framework |
| Database stack differs from submitted proposal | Update proposal and obtain instructor approval for PostgreSQL |

## 8. Delivery checklist

- [ ] Instructor confirms PostgreSQL stack change.
- [ ] Instructor confirms parallel-computing framework.
- [ ] TRP expansion is confirmed.
- [ ] Database schema and setup instructions are included.
- [ ] `.env` is excluded from version control.
- [ ] Passenger and administrator workflows are demonstrated.
- [ ] Concurrent seat reservation test passes.
- [ ] Benchmark methodology and results are documented.
- [ ] Final report and presentation are reviewed by all group members.
