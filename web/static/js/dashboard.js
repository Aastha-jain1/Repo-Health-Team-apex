(function () {
  const form = document.getElementById("dashboard-scan-form");
  const input = document.getElementById("dashboard-path-input");
  const submitBtn = document.getElementById("dashboard-scan-btn");
  const errorBox = document.getElementById("dashboard-scan-error");
  const errorText = document.getElementById("dashboard-scan-error-text");
  const skeleton = document.getElementById("dashboard-skeleton");
  const intel = document.getElementById("dashboard-intel");

  function setError(message) {
    if (!errorBox || !errorText || !input) return;
    if (message) {
      errorText.textContent = message;
      errorBox.hidden = false;
      input.classList.add("is-invalid");
    } else {
      errorText.textContent = "";
      errorBox.hidden = true;
      input.classList.remove("is-invalid");
    }
  }

  function setLoading(loading) {
    if (submitBtn) {
      submitBtn.disabled = loading;
      submitBtn.querySelector("span:last-child").textContent = loading
        ? "Scanning..."
        : "Analyze Repository";
    }
    if (skeleton && intel) {
      skeleton.classList.toggle("is-visible", loading);
      intel.style.opacity = loading ? "0.45" : "1";
    }
  }

  async function triggerScan(targetPath) {
    const trimmed = (targetPath || "").trim();
    if (!trimmed) {
      setError("Please enter a local repository or folder path before scanning.");
      if (input) input.focus();
      return;
    }

    setError("");
    setLoading(true);

    try {
      const response = await fetch("/api/scan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ path: trimmed }),
      });
      const data = await response.json();
      if (!response.ok) {
        setLoading(false);
        const msg = data.error || "Unable to scan the specified path.";
        setError(msg);
        window.RepoHealthUI.showToast("Scan failed", msg, "error");
        return;
      }

      window.RepoHealthUI.showToast(
        "Scan completed",
        `${data.scan.repo_name} scored ${data.scan.score}/100 (${data.scan.health_status}).`,
        "success"
      );
      window.location.href = `/?scanned=${data.scan_id}`;
    } catch (_err) {
      setLoading(false);
      setError("Network error while communicating with the local Flask scanner.");
      window.RepoHealthUI.showToast("Connection error", "Could not reach /api/scan.", "error");
    }
  }

  if (form) {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      triggerScan(input ? input.value : "");
    });
  }

  if (input) {
    input.addEventListener("input", () => setError(""));
  }

  document.querySelectorAll(".js-sample-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      const path = btn.getAttribute("data-path") || "";
      if (input) {
        input.value = path;
        input.focus();
        setError("");
      }
    });
  });

  document.querySelectorAll(".js-run-sample").forEach((btn) => {
    btn.addEventListener("click", () => {
      const path = btn.getAttribute("data-path") || "";
      if (input) input.value = path;
      triggerScan(path);
    });
  });
})();
