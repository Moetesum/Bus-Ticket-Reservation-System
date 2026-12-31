apiGet("/api/admin/reports/summary")
  .then(({ routes }) => {
    for (const r of routes) {
      addRow(document.getElementById("rows"), [`${r.origin} to ${r.destination}`, r.bookings, r.cancelled, r.revenue]);
    }
    const sum = (key) => routes.reduce((total, r) => total + r[key], 0);
    addRow(document.getElementById("totals"), ["Total", sum("bookings"), sum("cancelled"), sum("revenue")]);
  })
  .catch(showError);
