// SAMPLE DATA: replace with /api/admin/schedules calls when the backend is ready
const items = [
  { bus: "BT-101", route: "Karachi to Hyderabad", departure: "2027-01-10T08:00", arrival: "2027-01-10T11:00", fare: "1500", status: "scheduled" },
];
const columns = ["bus", "route", "departure", "arrival", "fare", "status"];
const newStatus = "scheduled";
const buttonLabel = () => "Cancel";
const changeStatus = (item) => {
  if (confirm(`Cancel the ${item.route} trip?`)) item.status = "cancelled";
};

function validate(item) {
  if (!item.bus || !item.route) return "Enter the bus number and route.";
  if (item.arrival <= item.departure) return "Arrival must be after departure.";
  return "";
}

const form = document.getElementById("add-form");
const table = document.getElementById("rows");
const message = document.getElementById("message");

function render() {
  table.textContent = "";
  for (const item of items) {
    const row = table.insertRow();
    for (const key of columns) row.insertCell().textContent = String(item[key]).replace("T", " ");
    const action = row.insertCell();
    if (item.status === "cancelled") continue;
    const button = document.createElement("button");
    button.className = "btn btn-sm btn-outline-secondary";
    button.textContent = buttonLabel(item);
    button.addEventListener("click", () => {
      changeStatus(item);
      render();
    });
    action.appendChild(button);
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const item = Object.fromEntries(new FormData(form));
  for (const key in item) item[key] = item[key].trim();
  message.textContent = validate(item);
  if (message.textContent) return;
  items.push({ ...item, status: newStatus });
  form.reset();
  render();
});

render();
