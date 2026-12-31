const table = document.getElementById("rows");

async function load() {
  const items = await apiGet("/api/admin/buses");
  table.textContent = "";
  for (const item of items) {
    const row = addRow(table, [item.registration_number, item.operator_name, item.bus_name, item.seat_capacity, item.is_active ? "active" : "inactive"]);
    addButton(row, item.is_active ? "Deactivate" : "Activate", async () => {
      await apiPost(`/api/admin/buses/${item.bus_id}/toggle`);
      await load();
    });
  }
}

handleForm("/api/admin/buses", load);
load().catch(showError);
