const list = document.getElementById("bookings");

function add(parent, tag, text = "", className = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  element.className = className;
  parent.appendChild(element);
  return element;
}

async function render() {
  let bookings;
  try {
    bookings = await apiGet("/api/bookings/me");
  } catch (error) {
    list.textContent = error.message;
    return;
  }
  list.textContent = "";
  if (!bookings.length) add(list, "p", "You have no bookings yet.");

  for (const booking of bookings) {
    const card = add(list, "div", "", "search-card mb-3");
    add(card, "h2", `${booking.origin} to ${booking.destination} (${booking.booking_reference})`, "h5");
    const departs = new Date(booking.departure_at);
    add(card, "p", `${departs.toLocaleString()} | Seats: ${booking.seats.join(", ")} | Rs. ${booking.total_amount}`, "mb-1");
    add(add(card, "p"), "span", booking.status, `status ${booking.status}`);

    if (booking.status === "confirmed" && departs > new Date()) {
      add(card, "button", "Cancel booking", "btn btn-outline-danger").addEventListener("click", async () => {
        if (!confirm(`Cancel booking ${booking.booking_reference}?`)) return;
        try {
          await apiPost(`/api/bookings/${booking.booking_id}/cancel`);
          await render();
        } catch (error) {
          alert(error.message);
        }
      });
    }
  }
}

render();
