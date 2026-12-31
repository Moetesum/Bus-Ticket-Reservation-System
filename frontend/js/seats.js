const scheduleId = Number(new URLSearchParams(location.search).get("schedule_id")) || 1;

let fare = 0;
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

async function loadSeats() {
  let data;
  try {
    data = await apiGet(`/api/schedules/${scheduleId}/seats`);
  } catch (error) {
    summary.textContent = error.message;
    return;
  }
  fare = data.fare;

  for (const { seat_number: number, taken } of data.seats) {
    const seat = document.createElement("button");
    seat.type = "button";
    seat.className = "seat";
    seat.textContent = number;

    if (taken) {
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
  update();
}

next.addEventListener("click", () => {
  const query = new URLSearchParams(location.search);
  query.set("schedule_id", scheduleId);
  query.set("seats", [...selected].sort((a, b) => a - b).join(","));
  location.href = `booking.html?${query}`;
});

loadSeats();
