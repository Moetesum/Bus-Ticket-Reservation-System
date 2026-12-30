// SAMPLE DATA: replace with /api/admin/buses calls when the backend is ready.
// The backend must also check that the user is an admin.
const buses = [
    { number: "BT-101", operator: "Sample Express", name: "Coach A", seats: 32, status: "active" },
    { number: "BT-202", operator: "Demo Lines", name: "Coach B", seats: 32, status: "active" },
  ];
  const table = document.getElementById("buses");
  const form = document.getElementById("bus-form");
  
  function render() {
    table.textContent = "";
    for (const bus of buses) {
      const row = table.insertRow();
      for (const value of [bus.number, bus.operator, bus.name, bus.seats, bus.status]) {
        row.insertCell().textContent = value;
      }
      const button = document.createElement("button");
      button.className = "btn btn-sm btn-outline-secondary";
      button.textContent = bus.status === "active" ? "Deactivate" : "Activate";
      button.addEventListener("click", () => {
        bus.status = bus.status === "active" ? "inactive" : "active";
        render();
      });
      row.insertCell().appendChild(button);
    }
  }
  
  if (form) {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const bus = Object.fromEntries(new FormData(form));
      const message = document.getElementById("message");
      bus.number = bus.number.trim();
      if (buses.some((b) => b.number.toLowerCase() === bus.number.toLowerCase())) {
        message.textContent = "That bus number already exists.";
        return;
      }
      message.textContent = "";
      buses.push({ ...bus, status: "active" });
      form.reset();
      render();
    });
    render();
  }