const params = new URLSearchParams(location.search);
const scheduleId = Number(params.get("schedule_id"));
const seats = (params.get("seats") || "").split(",").filter(Boolean);
const confirmButton = document.getElementById("confirm");
const message = document.getElementById("message");
const show = (id, text) => (document.getElementById(id).textContent = text);

async function loadReview() {
  confirmButton.disabled = true;
  if (!seats.length) {
    show("route", "No seats selected. Start a search from the home page.");
    return;
  }
  show("route", `${params.get("origin")} to ${params.get("destination")}, ${params.get("date")}`);
  show("seats", `Seats: ${seats.join(", ")}`);
  try {
    const { fare } = await apiGet(`/api/schedules/${scheduleId}/seats`);
    show("fare", `Fare: Rs. ${fare} x ${seats.length}`);
    show("total", `Total: Rs. ${fare * seats.length}`);
    confirmButton.disabled = false;
  } catch (error) {
    message.textContent = error.message;
  }
}

confirmButton.addEventListener("click", async () => {
  confirmButton.disabled = true; // prevents a double booking from a double click
  message.textContent = "Booking...";
  try {
    const booking = await apiPost("/api/bookings", { schedule_id: scheduleId, seats });
    message.textContent = `Booking confirmed. Reference: ${booking.booking_reference}. `;
    const link = message.appendChild(document.createElement("a"));
    link.textContent = "View my bookings";
    link.href = "my-bookings.html";
  } catch (error) {
    message.textContent = error.message; // e.g. "Please sign in to book."
    confirmButton.disabled = false;
  }
});

loadReview();
