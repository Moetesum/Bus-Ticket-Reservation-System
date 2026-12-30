# Bus Ticket Reservation System
## Implementation Guide

## 1. Technology stack

| Layer | Technology | Responsibility |
|---|---|---|
| Presentation | HTML5, CSS3, JavaScript, Bootstrap 5 | Screens, forms, seat map, responsive layout |
| Application | Python 3, Flask, Flask-CORS | REST endpoints, validation, authentication, business logic |
| Data | PostgreSQL 17, Psycopg 3 | Persistent relational data and transaction integrity |
| Testing | pytest, Flask test client, PostgreSQL test database | Unit, integration, and concurrency tests |
| Version control | Git | Source history and collaboration |

Use a supported Python version consistently across all group members. The current development machine has Python 3.14; verify that every required package supports the chosen interpreter. If a dependency is incompatible, use a supported Python version in a dedicated virtual environment rather than mixing system and Conda packages.

## 2. Current development environment

Project directory:

```text
Bus-Ticket-Reservation-System/
├── frontend/
│   ├── assets/
│   ├── css/
│   └── js/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   ├── services/
│   │   └── utils/
│   ├── requirements.txt
│   └── test_db.py
├── database/
├── docs/
├── tests/
├── .env
├── .env.example
├── .gitignore
└── README.md
```

Suggested final backend structure:

```text
backend/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── db.py
│   ├── routes/
│   │   ├── auth.py
│   │   ├── schedules.py
│   │   ├── bookings.py
│   │   └── admin.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── schedule_service.py
│   │   └── booking_service.py
│   └── utils/
│       ├── responses.py
│       └── validators.py
├── requirements.txt
└── run.py
```

## 3. Environment configuration

The project-root `.env` file is private and must not be committed. Example keys:

```env
DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=bus_ticket_reservation
DB_USER=bus_app
DB_PASSWORD=replace_with_local_password
FLASK_DEBUG=1
SECRET_KEY=replace_with_a_long_random_secret
```

Keep `.env.example` with placeholders only. Ensure `.gitignore` contains `.env`, `.venv/`, `__pycache__/`, and test/cache artifacts. Never send the real `.env` file to teammates or upload it to a public repository.

## 4. Python environment and dependencies

Activate the project's virtual environment before running Python:

```bash
source .venv/bin/activate
which python
python -m pip show psycopg
```

Install project dependencies from the project root:

```bash
python -m pip install -r backend/requirements.txt
```

The current project uses Flask, Flask-CORS, Psycopg 3 with its binary distribution, and python-dotenv. Add testing packages such as pytest to the requirements when the team starts writing tests.

## 5. Database connection troubleshooting

The command below previously succeeded on the development machine, proving that PostgreSQL accepts the `bus_app` credentials when entered interactively:

```bash
psql -h 127.0.0.1 -p 5432 -U bus_app -d bus_ticket_reservation -W
```

If the Python script still reports password authentication failure, check the following without printing the secret:

1. Confirm `.env` is in the project root, beside the `backend/` folder.
2. Confirm the key is exactly `DB_PASSWORD`, with no misspelling or extra spaces around the key.
3. Confirm the password in `.env` is the same one that worked in the interactive `psql` prompt.
4. If the password contains `#`, whitespace, quotes, or backslashes, enclose the value in double quotes and escape any embedded double quotes or backslashes according to dotenv syntax.
5. `load_dotenv()` defaults to `override=False`. A pre-existing shell environment variable can override the `.env` value. Check whether a variable is set without revealing it:

```bash
python -c "import os; print('DB_PASSWORD set in shell:', 'DB_PASSWORD' in os.environ)"
```

6. For a controlled local test, explicitly load the project `.env` with override enabled in a temporary diagnostic script, or change the loader to `load_dotenv(BASE_DIR / '.env', override=True)` if the project intentionally treats `.env` as authoritative in development. Do not blindly change this in production.
7. Never print or paste the password itself.

To check which file is being loaded, temporarily add a safe diagnostic:

```python
print("Project root:", BASE_DIR)
print("Environment file exists:", (BASE_DIR / ".env").is_file())
print("DB_PASSWORD loaded:", bool(os.getenv("DB_PASSWORD")))
```

Remove these diagnostic prints after troubleshooting.

## 6. Implementation phases

### Phase 1: Foundation
- Confirm project structure and virtual environment.
- Confirm PostgreSQL connection through Psycopg.
- Save and review `database/schema.sql`.
- Create tables and indexes.
- Insert small development records.

### Phase 2: Backend foundation
- Create Flask application factory.
- Configure environment loading and database connection handling.
- Add consistent JSON success/error responses.
- Add request validation and centralized error handling.
- Add authentication and role checks.

### Phase 3: Core passenger features
- Registration and login.
- Schedule search and schedule details.
- Seat availability.
- Transaction-safe booking.
- Booking history and cancellation.

### Phase 4: Admin features
- Bus management.
- Seat inventory management.
- Route management.
- Schedule management.
- Summary reports.

### Phase 5: Frontend integration
- Build responsive pages with Bootstrap.
- Connect forms and views to the Flask API using `fetch`.
- Display loading, empty, success, and error states.
- Refresh seat availability after booking conflicts.

### Phase 6: Parallel computing experiment
- Define a repeatable schedule-search/filter workload.
- Implement a sequential baseline.
- Implement a parallel version using the course-approved technology.
- Run identical datasets and verify identical results.
- Measure elapsed time over multiple repetitions.
- Report speedup and efficiency honestly.

**Course compliance:** MPI/OpenMP were identified as preferred by the instructor, while a three-tier API/frontend approach was also described as acceptable. Python multiprocessing is not MPI or OpenMP. Confirm whether multiprocessing is accepted for the parallel-computing experiment. If MPI is required, evaluate `mpi4py`; if OpenMP is required, agree on an appropriate language/runtime and integration approach with the instructor before implementation.

## 7. Parallel performance experiment

Suggested workload: filter a generated collection of bus schedule records by route, travel date, and status, then sort or aggregate the matches.

Suggested dataset sizes:
- 1,000 records
- 5,000 records
- 10,000 records

Measure with a monotonic high-resolution timer such as Python's `time.perf_counter()`. Run each version multiple times, discard or separately report warm-up runs, and compare the same input and output.

Formulas:

\[
\text{Speedup } S = \frac{T_s}{T_p}
\]

\[
\text{Efficiency } E = \frac{S}{N} \times 100\%
\]

Where:
- \(T_s\) = sequential execution time
- \(T_p\) = parallel execution time
- \(N\) = number of worker processes or processing units used

Parallel execution may be slower for small inputs because of process creation, communication, and data-transfer overhead. Report measured results rather than promising a speedup.

Keep this benchmark separate from live booking transactions. Do not parallelize seat allocation in a way that bypasses database transaction and uniqueness safeguards.

## 8. Testing plan

- Unit tests: validators, fare calculations, role checks, booking-reference generation.
- Integration tests: API endpoints against a dedicated test database.
- Database tests: foreign keys, unique constraints, check constraints, rollback behavior.
- Concurrency test: two independent transactions attempt the same schedule-seat pair; only one may commit an active reservation.
- Security tests: passenger cannot access another passenger's booking; passenger cannot call admin endpoints.
- Frontend tests: form validation, error messages, empty results, and seat-map refresh.
- Performance tests: sequential and parallel versions use identical data and return identical results.

Do not run destructive tests against the development database containing data you need. Create a separate test database.

## 9. Git collaboration

- Use feature branches and meaningful commits.
- Commit source code, SQL migrations/schema, documentation, and `.env.example`.
- Never commit `.env`, passwords, tokens, or database dumps containing personal data.
- Review changes before merging.
- Agree on API request/response formats before frontend and backend work proceed in parallel.

## 10. Definition of done

A feature is complete when its acceptance criteria pass, backend validation and authorization are present, database integrity is preserved, errors are handled, and relevant tests pass. The project is ready for demonstration when the passenger and admin flows work end-to-end and the parallel experiment is reproducible.
