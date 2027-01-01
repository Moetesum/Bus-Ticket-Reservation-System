// Shared helpers for the admin pages
const message = document.getElementById("message");
const showError = (error) => (message.textContent = error.message);

function addRow(section, values) {
  const row = section.insertRow();
  for (const value of values) {
    const cell = row.insertCell();
    const isStatus = ["active", "inactive", "scheduled", "cancelled"].includes(value);
    const target = isStatus ? cell.appendChild(document.createElement("span")) : cell;
    if (isStatus) target.className = `status ${value}`;
    target.textContent = value;
  }
  return row;
}

function addButton(row, label, onClick) {
  const button = document.createElement("button");
  button.className = "btn btn-sm btn-outline-secondary";
  button.textContent = label;
  button.addEventListener("click", () => onClick().catch(showError));
  row.insertCell().appendChild(button);
}

// Send the add form to the API, then reload the table
function handleForm(path, reload) {
  const form = document.getElementById("add-form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    message.textContent = "";
    try {
      await apiPost(path, Object.fromEntries(new FormData(form)));
      form.reset();
      await reload();
    } catch (error) {
      showError(error);
    }
  });
}
