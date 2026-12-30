// SAMPLE DATA: replace with GET /api/admin/reports when the backend is ready.
// revenue counts confirmed bookings only.
const report = [
  { route: "Karachi to Hyderabad", bookings: 12, cancelled: 2, revenue: 15000 },
  { route: "Karachi to Sukkur", bookings: 8, cancelled: 1, revenue: 8400 },
];

function addRow(section, values) {
  const row = section.insertRow();
  for (const value of values) row.insertCell().textContent = value.toLocaleString("en-PK");
}

for (const item of report) {
  addRow(document.getElementById("rows"), [item.route, item.bookings, item.cancelled, item.revenue]);
}

const sum = (key) => report.reduce((total, item) => total + item[key], 0);
addRow(document.getElementById("totals"), ["Total", sum("bookings"), sum("cancelled"), sum("revenue")]);
