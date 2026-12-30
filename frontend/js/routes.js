// SAMPLE DATA: replace with /api/admin/routes calls when the backend is ready
const items = [
  { origin: "Karachi", destination: "Hyderabad", status: "active" },
  { origin: "Karachi", destination: "Sukkur", status: "active" },
];
const columns = ["origin", "destination", "status"];
const newStatus = "active";
const buttonLabel = (item) => (item.status === "active" ? "Deactivate" : "Activate");
const changeStatus = (item) => (item.status = item.status === "active" ? "inactive" : "active");

function validate(item) {
  const same = (a, b) => a.toLowerCase() === b.toLowerCase();
  if (!item.origin || !item.destination) return "Enter both cities.";
  if (same(item.origin, item.destination)) return "From and To must be different.";
  if (items.some((r) => same(r.origin, item.origin) && same(r.destination, item.destination))) {
    return "That route already exists.";
  }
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
