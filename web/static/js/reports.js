(function () {
  const modal = document.getElementById("report-preview-modal");
  const closeBtn = document.getElementById("close-preview-modal");
  const titleEl = document.getElementById("modal-report-title");
  const metaEl = document.getElementById("modal-report-meta");
  const summaryEl = document.getElementById("modal-report-summary");
  const preEl = document.getElementById("modal-report-pre");
  const copyBtn = document.getElementById("modal-copy-btn");
  const jsonLink = document.getElementById("modal-json-link");
  const htmlLink = document.getElementById("modal-html-link");

  let currentRawReport = "";

  function openModal() {
    if (modal) modal.classList.add("is-open");
  }

  function closeModal() {
    if (modal) modal.classList.remove("is-open");
  }

  if (closeBtn) closeBtn.addEventListener("click", closeModal);
  if (modal) {
    modal.addEventListener("click", (event) => {
      if (event.target === modal) closeModal();
    });
  }
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeModal();
  });

  if (copyBtn) {
    copyBtn.addEventListener("click", () => {
      if (currentRawReport) {
        window.RepoHealthUI.copyToClipboard(currentRawReport, "Report copied to clipboard.");
      }
    });
  }

  document.querySelectorAll(".js-preview-report").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const scanId = btn.dataset.scanId;
      if (!scanId) return;

      if (titleEl) titleEl.textContent = "Loading report...";
      if (metaEl) metaEl.textContent = "";
      if (summaryEl) summaryEl.innerHTML = "";
      if (preEl) preEl.textContent = "Fetching report data...";
      openModal();

      try {
        const res = await fetch(`/api/scans/${scanId}`);
        const data = await res.json();
        if (!res.ok || !data.scan) {
          if (preEl) preEl.textContent = data.error || "Could not load report.";
          return;
        }
        const s = data.scan;
        const ui = window.RepoHealthUI;
        currentRawReport = s.raw_report_text || "";

        if (titleEl) titleEl.textContent = `${s.repo_name} — Health Report`;
        if (metaEl) metaEl.textContent = `${s.repo_path} · Score ${s.score}/100 (${s.health_status})`;
        if (summaryEl) {
          summaryEl.innerHTML = `
            <div style="display:flex; flex-wrap:wrap; gap:8px; align-items:center;">
              <span class="badge ${ui.badgeClassForTone(s.health_tone)}">${s.score}/100 · ${ui.escapeHtml(s.health_status)}</span>
              <span class="badge badge-neutral">${s.metrics.total_findings} finding(s)</span>
              <span class="badge ${s.metrics.security_risks > 0 ? "badge-critical" : "badge-success"}">${s.metrics.security_risks} security risk(s)</span>
              <span class="badge badge-neutral">${s.size_checks.regular_count} files</span>
            </div>
          `;
        }
        if (preEl) preEl.textContent = currentRawReport;
        if (jsonLink) jsonLink.href = `/api/scans/${scanId}/report.json`;
        if (htmlLink) htmlLink.href = `/api/scans/${scanId}/report.html`;
      } catch (_err) {
        if (preEl) preEl.textContent = "Network error loading report preview.";
      }
    });
  });
})();
