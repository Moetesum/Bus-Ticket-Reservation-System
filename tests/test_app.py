from concurrent.futures import ThreadPoolExecutor


def book(client, schedule_id, seats):
    return client.post("/api/bookings", json={"schedule_id": schedule_id, "seats": seats})


def test_duplicate_email_is_rejected(new_user):
    client = new_user("a@test.com")
    response = client.post(
        "/api/auth/register",
        json={"name": "Again", "email": "A@Test.com", "password": "password123"},
    )
    assert response.status_code == 409


def test_wrong_password_is_rejected(new_user):
    client = new_user("a@test.com")
    response = client.post("/api/auth/login", json={"email": "a@test.com", "password": "wrong"})
    assert response.status_code == 401


def test_booking_needs_sign_in(app, schedule_id):
    assert book(app.test_client(), schedule_id, ["1"]).status_code == 401


def test_only_admins_reach_admin_api(app, new_user):
    assert app.test_client().get("/api/admin/buses").status_code == 401
    assert new_user("a@test.com").get("/api/admin/buses").status_code == 403


def test_only_one_of_ten_users_gets_the_seat(new_user, schedule_id):
    clients = [new_user(f"user{i}@test.com") for i in range(10)]
    with ThreadPoolExecutor(max_workers=10) as pool:
        codes = list(pool.map(lambda c: book(c, schedule_id, ["7"]).status_code, clients))
    assert sorted(codes) == [201] + [409] * 9


def test_cancelled_seat_can_be_booked_again(new_user, schedule_id):
    first, second = new_user("a@test.com"), new_user("b@test.com")
    assert book(first, schedule_id, ["3"]).status_code == 201
    booking_id = first.get("/api/bookings/me").get_json()["data"][0]["booking_id"]

    # Another user must not be able to cancel it
    assert second.post(f"/api/bookings/{booking_id}/cancel", json={}).status_code == 409
    assert first.post(f"/api/bookings/{booking_id}/cancel", json={}).status_code == 200
    assert book(second, schedule_id, ["3"]).status_code == 201


def test_pages_are_protected_by_role(app, new_user):
    anonymous, user = app.test_client(), new_user("p@test.com")
    for path in ["/", "/index.html", "/admin/dashboard.html", "/js/../admin/dashboard.html"]:
        assert anonymous.get(path).headers["Location"] == "/login.html"
    assert anonymous.get("/login.html").status_code == 200
    assert user.get("/admin/dashboard.html").headers["Location"] == "/index.html"
    assert user.get("/index.html").status_code == 200
