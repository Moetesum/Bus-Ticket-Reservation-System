apiGet("/api/admin/reports/summary")
  .then(({ counts }) => {
    for (const [id, value] of Object.entries(counts)) document.getElementById(id).textContent = value;
  })
  .catch(showError);
