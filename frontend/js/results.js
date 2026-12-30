const params = new URLSearchParams(location.search);
const origin = (params.get("origin") || "").trim();
const destination = (params.get("destination") || "").trim();
const date = params.get("date") || "";
const list = document.getElementById("results");

// Used only while USE_SAMPLE_DATA is true (see api.js)
const sampleTrips = [
  { schedule_id: 1, operator_name: "Sample Express", bus_name: "Coach A", origin, destination,
    departure_at: `${date}T08:00`, arrival_at: `${date}T13:00`, fare: 1500, available_seats: 20 },
  { schedule_id: 2, operator_name: "Demo Lines", bus_name: "Coach B", origin, destination,
    departure_at: `${date}T21:30`, arrival_at: `${date}T23:45`, fare: 1200, available_seats: 0 },
];

// textContent keeps typed or server text from running as HTML
function add(parent, tag, text = "", className = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  element.className = className;
  parent.appendChild(element);
  return element;
}

const time = (value) =>
  new Date(value).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

async function showTrips() {
  if (!origin || !destination || !date) {
    add(list, "p", "Start a search from the home page.");
    return;
  }
  const subtitle = document.getElementById("subtitle");
  subtitle.textContent = "Loading trips...";

  let trips;
  try {
    trips = USE_SAMPLE_DATA ? sampleTrips : await apiGet("/api/schedules", { origin, destination, date });
  } catch (error) {
    subtitle.textContent = "";
    add(list, "p", `Could not load trips. ${error.message}`, "error");
    return;
  }

  subtitle.textContent = `${origin} to ${destination}, ${date}${USE_SAMPLE_DATA ? " (sample trips)" : ""}`;
  if (!trips.length) add(list, "p", "No trips found for this date.");

  for (const trip of trips) {
    const card = add(list, "div", "", "search-card mb-3");
    add(card, "h2", `${trip.operator_name}, ${trip.bus_name}`, "h5");
    add(card, "p", `${time(trip.departure_at)} to ${time(trip.arrival_at)}`, "mb-1");
    add(card, "p", `Rs. ${trip.fare} | ${trip.available_seats} seats left`, "muted");

    if (trip.available_seats > 0) {
      const link = add(card, "a", "View seats", "btn btn-search");
      link.href = `seats.html?${new URLSearchParams({ origin, destination, date, schedule_id: trip.schedule_id })}`;
    } else {
      add(card, "button", "Sold out", "btn btn-secondary").disabled = true;
    }
  }
}

showTrips();
