from getpass import getpass

from werkzeug.security import generate_password_hash

from app.db import get_connection

email = input("Admin email: ").strip().lower()
password = getpass("Admin password (8+ characters): ")

if "@" not in email or len(password) < 8:
    raise SystemExit("Enter a valid email and at least 8 characters.")

with get_connection() as connection:
    connection.execute(
        "INSERT INTO users (full_name, email, password_hash, role) "
        "VALUES ('Admin', %s, %s, 'admin')",
        (email, generate_password_hash(password)),
    )
print("Admin created:", email)
