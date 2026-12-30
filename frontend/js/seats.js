const scheduleId = Number(new URLSearchParams(location.search).get("schedule_id")) || 1;

// SAMPLE DATA: replace with GET /api/schedules/{id}/seats when the backend is ready
const fare = scheduleId === 2 ? 1200 : 1500;
const taken = [3, 4, 11, 18];
const selected = new Set();

const map = document.getElementById("seat-map");
const summary = document.getElementById("summary");
const next = document.getElementById("continue");

function update() {
  const seats = [...selected].sort((a, b) => a - b);
  summary.textContent = seats.length
    ? `Seats: ${seats.join(", ")} | Total: Rs. ${seats.length * fare}`
    : "No seats selected.";
  next.disabled = seats.length === 0;
}

for (let number = 1; number <= 32; number++) {
  const seat = document.createElement("button");
  seat.type = "button";
  seat.className = "seat";
  seat.textContent = number;

  if (taken.includes(number)) {
    seat.disabled = true;
    seat.textContent = `${number} ✕`;
    seat.setAttribute("aria-label", `Seat ${number}, taken`);
  } else {
    seat.setAttribute("aria-pressed", "false");
    seat.addEventListener("click", () => {
      const picked = !selected.has(number);
      picked ? selected.add(number) : selected.delete(number);
      seat.setAttribute("aria-pressed", String(picked));
      seat.textContent = picked ? `${number} ✓` : number;
      update();
    });
  }
  map.appendChild(seat);
}

next.addEventListener("click", () => {
  const query = new URLSearchParams(location.search);
  query.set("schedule_id", scheduleId);
  query.set("seats", [...selected].sort((a, b) => a - b).join(","));
  location.href = `booking.html?${query}`;
});

update();