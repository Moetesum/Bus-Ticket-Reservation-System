// When someone is signed in, swap the Sign In and Register links for Sign out
apiGet("/api/auth/me")
  .then((user) => {
    const signIn = document.querySelector('.site-nav a[href="login.html"]');
    document.querySelector('.site-nav a[href="register.html"]').remove();
    signIn.textContent = `Sign out (${user.full_name})`;
    signIn.href = "#";
    signIn.addEventListener("click", async (event) => {
      event.preventDefault();
      await apiPost("/api/auth/logout");
      location.reload();
    });
  })
  .catch(() => {}); // not signed in: keep the normal links
