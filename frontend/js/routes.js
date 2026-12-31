const table = document.getElementById("rows");

async function load() {
  const items = await apiGet("/api/admin/routes");
  table.textContent = "";
  for (const item of items) {
    const row = addRow(table, [item.origin, item.destination, item.is_active ? "active" : "inactive"]);
    addButton(row, item.is_active ? "Deactivate" : "Activate", async () => {
      await apiPost(`/api/admin/routes/${item.route_id}/toggle`);
      await load();
    });
  }
}

handleForm("/api/admin/routes", load);
load().catch(showError);
