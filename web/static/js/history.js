(function () {
  const searchInput = document.getElementById("history-search");
  const sortSelect = document.getElementById("history-sort");
  const tbody = document.getElementById("history-tbody");
  const countBadge = document.getElementById("history-count-badge");
  const noMatch = document.getElementById("history-no-match");

  function refreshRows() {
    if (!tbody) return;
    const rows = Array.from(tbody.querySelectorAll("tr"));
    const query = (searchInput ? searchInput.value : "").trim().toLowerCase();
    const sortMode = sortSelect ? sortSelect.value : "newest";

    rows.sort((a, b) => {
      if (sortMode === "score-desc") return Number(b.dataset.score) - Number(a.dataset.score);
      if (sortMode === "score-asc") return Number(a.dataset.score) - Number(b.dataset.score);
      if (sortMode === "findings-desc") return Number(b.dataset.findings) - Number(a.dataset.findings);
      return Number(a.dataset.order) - Number(b.dataset.order);
    });

    rows.forEach((row) => tbody.appendChild(row));

    let shown = 0;
    rows.forEach((row) => {
      const match =
        !query ||
        (row.dataset.name || "").includes(query) ||
        (row.dataset.path || "").includes(query);
      row.style.display = match ? "" : "none";
      if (match) shown += 1;
    });

    if (countBadge) {
      countBadge.textContent = `${shown} shown`;
    }
    if (noMatch) {
      noMatch.style.display = shown === 0 ? "block" : "none";
    }
  }

  if (searchInput) searchInput.addEventListener("input", refreshRows);
  if (sortSelect) sortSelect.addEventListener("change", refreshRows);

  document.querySelectorAll(".js-delete-scan").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = btn.dataset.scanId;
      const name = btn.dataset.repoName || "scan";
      btn.disabled = true;

      try {
        const res = await fetch(`/api/scans/${id}`, { method: "DELETE" });
        if (!res.ok) {
          btn.disabled = false;
          window.RepoHealthUI.showToast("Delete failed", "Could not remove scan record.", "error");
          return;
        }
        const row = btn.closest("tr");
        if (row) row.remove();
        refreshRows();
        window.RepoHealthUI.showToast("Scan removed", `Deleted history entry for ${name}.`, "success");
        if (tbody && tbody.querySelectorAll("tr").length === 0) {
          window.location.reload();
        }
      } catch (_err) {
        btn.disabled = false;
        window.RepoHealthUI.showToast("Connection error", "Failed to reach server.", "error");
      }
    });
  });
})();
