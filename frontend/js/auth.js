const form = document.getElementById("auth-form");
const message = document.getElementById("message");

form.addEventListener("submit", (event) => {
  event.preventDefault();

  const confirmField = form.elements.confirm; // only on the register page
  if (confirmField && confirmField.value !== form.elements.password.value) {
    message.className = "error";
    message.textContent = "Passwords do not match.";
    return;
  }

  // Replace with POST /api/auth/login or /api/auth/register. Never store the password in the browser.
  message.className = "muted";
  message.textContent = "Demo only: accounts will work when the backend is connected.";
});