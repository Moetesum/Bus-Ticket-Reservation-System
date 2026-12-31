const table = document.getElementById("rows");
const form = document.getElementById("add-form");
const localTime = (value) => new Date(value).toLocaleString();

async function load() {
  const items = await apiGet("/api/admin/schedules");
  table.textContent = "";
  for (const item of items) {
    const route = `${item.origin} to ${item.destination}`;
    const row = addRow(table, [item.registration_number, route, localTime(item.departure_at),
      localTime(item.arrival_at), item.fare, item.status]);
    if (item.status !== "scheduled") continue;
    addButton(row, "Cancel", async () => {
      if (!confirm(`Cancel the ${route} trip? Its bookings will be cancelled too.`)) return;
      await apiPost(`/api/admin/schedules/${item.schedule_id}/cancel`);
      await load();
    });
  }
}

async function fillChoices() {
  const [buses, routes] = await Promise.all([apiGet("/api/admin/buses"), apiGet("/api/admin/routes")]);
  for (const bus of buses.filter((b) => b.is_active)) {
    form.elements.bus_id.add(new Option(`${bus.registration_number} (${bus.bus_name})`, bus.bus_id));
  }
  for (const route of routes.filter((r) => r.is_active)) {
    form.elements.route_id.add(new Option(`${route.origin} to ${route.destination}`, route.route_id));
  }
}

handleForm("/api/admin/schedules", load);
fillChoices().then(load).catch(showError);
