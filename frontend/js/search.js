const form = document.getElementById("search-form");
const error = document.getElementById("error");

// Don't allow a date in the past (uses local time)
const now = new Date();
now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
document.getElementById("date").min = now.toISOString().slice(0, 10);

form.addEventListener("submit", (event) => {
  const origin = form.origin.value.trim().toLowerCase();
  const destination = form.destination.value.trim().toLowerCase();
  error.textContent = "";

  if (!origin || !destination) {
    event.preventDefault();
    error.textContent = "Enter both cities.";
  } else if (origin === destination) {
    event.preventDefault();
    error.textContent = "From and To must be different.";
  }
});
