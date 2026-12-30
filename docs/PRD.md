# Product Requirements Document (PRD)
## Bus Ticket Reservation System

| Field | Value |
|---|---|
| Product | Bus Ticket Reservation System (BTRS) |
| Course | Parallel and Distributed Computing Systems (PnDC) |
| Institution | KIET |
| Architecture | Three-tier architecture |
| Version | Draft 1.0 |
| Status | Working project requirements |

## 1. Product overview

The Bus Ticket Reservation System is a web-based academic project that allows passengers to search scheduled bus trips, view seat availability, reserve seats, and manage their bookings. Administrators manage buses, seats, routes, schedules, and basic operational reports.

The system also includes a controlled parallel-computing experiment comparing a sequential schedule-processing workload with a parallel implementation. The experiment is separate from transactional seat reservation.

## 2. Problem statement

Manual or fragmented bus reservation processes can make it difficult to find trips, check seat availability, and maintain accurate booking records. Concurrent reservation attempts can also create duplicate seat allocations if the system does not enforce database-level integrity.

The project will demonstrate how a three-tier application can provide a centralized booking workflow while using PostgreSQL transactions and constraints to protect seat allocation.

## 3. Goals

1. Provide a clear passenger trip-search and reservation workflow.
2. Provide administrator tools for maintaining buses, routes, and schedules.
3. Prevent more than one active reservation for the same seat on the same schedule.
4. Preserve booking history after cancellation.
5. Separate frontend, backend, and database responsibilities.
6. Measure sequential and parallel performance on a repeatable schedule-processing workload.
7. Produce a demonstrable, testable academic application.

## 4. Non-goals and scope boundaries

The initial academic release does not require:
- Integration with real bus operators or live external inventory.
- Real payment gateway processing.
- SMS or WhatsApp notifications.
- Mobile native applications.
- GPS/live bus tracking.
- Complex loyalty, discount, or multi-company settlement systems.

These may be considered future enhancements if time and instructor approval permit.

## 5. Users and personas

### Passenger
A person who wants to search trips, compare departure times and fares, select seats, and manage reservations.

### Administrator
A staff member responsible for maintaining bus inventory, routes, schedules, and viewing booking summaries.

## 6. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | A visitor can register using name, email, and password. | Must |
| FR-02 | A registered user can sign in and sign out. | Must |
| FR-03 | A passenger can search schedules by origin, destination, and date. | Must |
| FR-04 | A passenger can view schedule details and seat availability. | Must |
| FR-05 | A passenger can select one or more available seats. | Must |
| FR-06 | An authenticated passenger can confirm a booking. | Must |
| FR-07 | The backend calculates the booking total using server-side fare data. | Must |
| FR-08 | A passenger can view their own booking history and details. | Must |
| FR-09 | A passenger can cancel an eligible booking according to the configured policy. | Should |
| FR-10 | An administrator can create and update buses and seat inventory. | Must |
| FR-11 | An administrator can create and update routes. | Must |
| FR-12 | An administrator can create, update, and cancel schedules. | Must |
| FR-13 | An administrator can view basic booking and schedule reports. | Should |
| FR-14 | The system provides a sequential and parallel benchmark for schedule processing. | Must |
| FR-15 | The system handles unavailable-seat conflicts without creating duplicate active reservations. | Must |

## 7. Non-functional requirements

### Security
- Store password hashes only.
- Use authenticated sessions or another instructor-approved authentication method.
- Enforce passenger/admin authorization on the backend.
- Keep secrets in environment variables.
- Validate all input on the server.
- Avoid exposing stack traces or database details to clients.

### Reliability and data integrity
- Use database transactions for booking and cancellation.
- Enforce unique email, bus registration, bus seat number, booking reference, and active schedule-seat reservation.
- Roll back incomplete bookings.
- Preserve cancelled booking history.

### Usability and accessibility
- Provide responsive layouts for desktop and mobile browser sizes.
- Use clear labels, readable contrast, keyboard-accessible forms, and understandable validation messages.
- Distinguish available, selected, and unavailable seats using both color and text/shape cues.

### Performance
- Paginate or limit large schedule and booking lists.
- Add indexes for common schedule and booking lookups.
- Measure performance using a repeatable experiment and report actual results.

### Maintainability
- Keep routes/controllers, business services, database access, and frontend assets separated.
- Use consistent API response formats.
- Maintain schema and setup documentation.

## 8. Business rules

1. Only authenticated passengers can create bookings.
2. A passenger can view and cancel only their own bookings, except an administrator acting under authorized policy.
3. A schedule must be active/scheduled and not already departed to accept a booking.
4. A seat must belong to the bus assigned to the selected schedule.
5. A seat can have at most one active reservation for a given schedule.
6. The server determines the fare and total amount.
7. A cancellation releases active seat allocation but does not erase booking history.
8. Administrators alone can manage buses, routes, schedules, and seat inventory.
9. The cancellation cutoff and refund policy are configuration decisions pending confirmation.

## 9. Proposed user experience

Passenger flow:
Home → Search → Results → Trip details → Seat selection → Sign in/register if needed → Booking review → Confirmation → My bookings.

Administrator flow:
Admin sign-in → Dashboard → Manage buses/seats → Manage routes → Manage schedules → View reports.

## 10. Proposed system architecture

- Presentation tier: HTML, CSS, JavaScript, Bootstrap 5.
- Application tier: Python Flask REST API, validation, authorization, business services.
- Data tier: PostgreSQL relational database.

The frontend communicates with the Flask API over HTTP using JSON. The backend is the only application tier that accesses the database.

## 11. Success metrics and acceptance criteria

- Passenger can complete registration and sign-in.
- Search returns matching schedules for valid input.
- Seat map reflects active reservations.
- A successful booking creates one booking and its seat records.
- Two concurrent attempts for the same schedule-seat pair cannot both succeed.
- Cancellation releases active reservations while preserving history.
- Passenger access to another passenger's booking is denied.
- Non-admin access to admin endpoints is denied.
- Sequential and parallel benchmark outputs are equivalent.
- Benchmark results include dataset size, worker count, repetitions, elapsed times, speedup, and efficiency.

## 12. Assumptions, dependencies, and open decisions

- PostgreSQL is the selected database, replacing the MySQL database named in the earlier proposal. The proposal and any submitted documents must be updated, and the instructor should approve the stack change.
- The instructor's preferred parallel technology is MPI/OpenMP. Confirm whether Python multiprocessing is acceptable for this project. Do not describe multiprocessing as MPI or OpenMP.
- Confirm cancellation/refund rules.
- Confirm whether the project needs a payment simulation or only a booking confirmation.
- Confirm the required deployment/demo environment.
- Confirm the exact meaning of the requested document acronym “TRP”.
