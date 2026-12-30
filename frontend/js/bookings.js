// SAMPLE DATA: replace with GET /api/bookings/me when the backend is ready
const bookings = [
  { reference: "DEMO-001", route: "Karachi to Hyderabad", date: "2027-01-10", seats: [5, 6], total: 3000, status: "confirmed" },
  { reference: "DEMO-002", route: "Karachi to Sukkur", date: "2026-12-05", seats: [12], total: 1200, status: "cancelled" },
];
const list = document.getElementById("bookings");

function add(parent, tag, text = "", className = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  element.className = className;
  parent.appendChild(element);
  return element;
}

function render() {
  list.textContent = "";
  if (!bookings.length) add(list, "p", "You have no bookings yet.");

  for (const booking of bookings) {
    const card = add(list, "div", "", "search-card mb-3");
    add(card, "h2", `${booking.route} (${booking.reference})`, "h5");
    add(card, "p", `${booking.date} | Seats: ${booking.seats.join(", ")} | Rs. ${booking.total}`, "mb-1");
    add(card, "p", `Status: ${booking.status}`, "muted");

    if (booking.status === "confirmed") {
      add(card, "button", "Cancel booking", "btn btn-outline-danger").addEventListener("click", () => {
        if (!confirm(`Cancel booking ${booking.reference}?`)) return;
        // Replace with PATCH /api/bookings/{id}/cancel; update the status only after it succeeds
        booking.status = "cancelled";
        render();
      });
    }
  }
}

render();