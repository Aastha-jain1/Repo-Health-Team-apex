(function () {
  const list = document.getElementById("results-findings-list");
  const severityGroup = document.getElementById("severity-filters");
  const categorySelect = document.getElementById("category-filter");
  const sortSelect = document.getElementById("sort-findings");
  const searchInput = document.getElementById("search-findings");
  const countBadge = document.getElementById("visible-findings-count");
  const emptyMatches = document.getElementById("no-filter-matches");
  const resetBtn = document.getElementById("reset-filters-btn");
  const rescanBtn = document.getElementById("rescan-btn");
  const copySummaryBtn = document.getElementById("copy-summary-btn");

  let activeSeverity = "all";

  function applyFilters() {
    if (!list) return;
    const cards = Array.from(list.querySelectorAll(".finding-card"));
    if (!cards.length) return;

    const category = categorySelect ? categorySelect.value : "all";
    const query = (searchInput ? searchInput.value : "").trim().toLowerCase();
    const sortMode = sortSelect ? sortSelect.value : "severity";

    cards.sort((a, b) => {
      if (sortMode === "path") {
        return (a.dataset.path || "").localeCompare(b.dataset.path || "");
      }
      if (sortMode === "category") {
        return (a.dataset.category || "").localeCompare(b.dataset.category || "") ||
          Number(a.dataset.order) - Number(b.dataset.order);
      }
      return Number(a.dataset.order) - Number(b.dataset.order);
    });

    cards.forEach((card) => list.appendChild(card));

    let visible = 0;
    cards.forEach((card) => {
      const matchSeverity = activeSeverity === "all" || card.dataset.severity === activeSeverity;
      const matchCategory = category === "all" || card.dataset.category === category;
      const matchQuery =
        !query ||
        (card.dataset.path || "").includes(query) ||
        (card.dataset.title || "").includes(query);

      const show = matchSeverity && matchCategory && matchQuery;
      card.style.display = show ? "" : "none";
      if (show) visible += 1;
    });

    if (countBadge) {
      countBadge.textContent = `${visible} shown`;
    }
    if (emptyMatches) {
      emptyMatches.style.display = visible === 0 ? "block" : "none";
    }
  }

  if (severityGroup) {
    severityGroup.querySelectorAll(".filter-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        severityGroup.querySelectorAll(".filter-pill").forEach((p) => p.classList.remove("is-active"));
        pill.classList.add("is-active");
        activeSeverity = pill.dataset.severity || "all";
        applyFilters();
      });
    });
  }

  if (categorySelect) categorySelect.addEventListener("change", applyFilters);
  if (sortSelect) sortSelect.addEventListener("change", applyFilters);
  if (searchInput) searchInput.addEventListener("input", applyFilters);

  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      activeSeverity = "all";
      if (severityGroup) {
        severityGroup.querySelectorAll(".filter-pill").forEach((p) => {
          p.classList.toggle("is-active", p.dataset.severity === "all");
        });
      }
      if (categorySelect) categorySelect.value = "all";
      if (sortSelect) sortSelect.value = "severity";
      if (searchInput) searchInput.value = "";
      applyFilters();
    });
  }

  if (rescanBtn) {
    rescanBtn.addEventListener("click", async () => {
      const targetPath = rescanBtn.dataset.path || "";
      const label = rescanBtn.dataset.label || "";
      rescanBtn.disabled = true;
      rescanBtn.querySelector("span:last-child").textContent = "Re-scanning...";

      try {
        const res = await fetch("/api/scan", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ path: targetPath, label: label || null }),
        });
        const data = await res.json();
        if (!res.ok) {
          rescanBtn.disabled = false;
          rescanBtn.querySelector("span:last-child").textContent = "Re-scan";
          window.RepoHealthUI.showToast("Re-scan failed", data.error || "Could not re-scan.", "error");
          return;
        }
        window.RepoHealthUI.showToast("Re-scan completed", `Updated score: ${data.scan.score}/100`, "success");
        window.location.href = `/scans/${data.scan_id}`;
      } catch (_err) {
        rescanBtn.disabled = false;
        rescanBtn.querySelector("span:last-child").textContent = "Re-scan";
        window.RepoHealthUI.showToast("Connection error", "Failed to reach /api/scan.", "error");
      }
    });
  }

  if (copySummaryBtn) {
    copySummaryBtn.addEventListener("click", () => {
      const dataEl = document.getElementById("scan-raw-report-data");
      const rawText = dataEl ? JSON.parse(dataEl.textContent) : "";
      window.RepoHealthUI.copyToClipboard(rawText, "Plain-text review report copied.");
    });
  }
})();
