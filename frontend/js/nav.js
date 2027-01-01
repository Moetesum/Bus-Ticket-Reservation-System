// Builds the same top bar on every page, based on the signed-in user's role
(async () => {
  const bar = document.querySelector(".site-nav .container");
  let user = null;
  try { user = await apiGet("/api/auth/me"); } catch { /* signed out */ }

  const links = !user ? [["/login.html", "Sign in"], ["/register.html", "Register"]]
    : user.role === "admin"
      ? ["dashboard", "buses", "routes", "schedules", "reports"]
          .map((p) => [`/admin/${p}.html`, p[0].toUpperCase() + p.slice(1)])
      : [["/index.html", "Search"], ["/my-bookings.html", "My bookings"]];

  bar.textContent = "";
  bar.className = "container";
  const add = (tag, text, className) => {
    const element = bar.appendChild(document.createElement(tag));
    element.textContent = text;
    element.className = className;
    return element;
  };
  add("a", "BusGo", "brand").href = "/";
  for (const [href, label] of links) {
    const link = add("a", label, "nav-item-link");
    link.href = href;
    if (location.pathname === href) link.setAttribute("aria-current", "page");
  }
  if (user) {
    add("button", `Sign out (${user.full_name})`, "nav-item-link").addEventListener("click", async () => {
      await apiPost("/api/auth/logout");
      location.href = "/login.html";
    });
  }
})();
