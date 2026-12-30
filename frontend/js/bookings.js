const params = new URLSearchParams(location.search);
const seats = (params.get("seats") || "").split(",").filter(Boolean);
const confirmButton = document.getElementById("confirm");
const show = (id, text) => (document.getElementById(id).textContent = text);

// SAMPLE fare for display only: the backend must calculate the real total
const fare = params.get("schedule_id") === "2" ? 1200 : 1500;

if (!seats.length) {
  show("route", "No seats selected. Start a search from the home page.");
  confirmButton.disabled = true;
} else {
  show("route", `${params.get("origin")} to ${params.get("destination")}, ${params.get("date")}`);
  show("seats", `Seats: ${seats.join(", ")}`);
  show("fare", `Fare: Rs. ${fare} x ${seats.length}`);
  show("total", `Total: Rs. ${fare * seats.length}`);
}

// Replace with POST /api/bookings; show a reference only after the API reports success
confirmButton.addEventListener("click", () => {
  show("message", "Demo only: nothing is booked yet because the backend is not connected.");
});