const form = document.getElementById("auth-form");
const message = document.getElementById("message");

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const confirmField = form.elements.confirm; // only on the register page
  if (confirmField && confirmField.value !== form.elements.password.value) {
    message.className = "error";
    message.textContent = "Passwords do not match.";
    return;
  }

  message.className = "muted";
  message.textContent = "Please wait...";

  // The register page has a confirm field; the sign-in page does not
  const path = confirmField ? "/api/auth/register" : "/api/auth/login";
  try {
    const user = await apiPost(path, Object.fromEntries(new FormData(form)));
    location.href = user.role === "admin" ? "/admin/dashboard.html" : "/index.html";
  } catch (error) {
    message.className = "error";
    message.textContent = error.message;
  }
});
