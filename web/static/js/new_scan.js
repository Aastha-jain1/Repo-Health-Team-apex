(function () {
  const form = document.getElementById("new-scan-form");
  const pathInput = document.getElementById("new-scan-path");
  const labelInput = document.getElementById("new-scan-label");
  const submitBtn = document.getElementById("new-scan-submit");
  const errorBox = document.getElementById("new-scan-error");
  const errorText = document.getElementById("new-scan-error-text");
  const skeleton = document.getElementById("new-scan-skeleton");

  function setError(message) {
    if (!errorBox || !errorText || !pathInput) return;
    if (message) {
      errorText.textContent = message;
      errorBox.hidden = false;
      pathInput.classList.add("is-invalid");
    } else {
      errorText.textContent = "";
      errorBox.hidden = true;
      pathInput.classList.remove("is-invalid");
    }
  }

  function setLoading(loading) {
    if (submitBtn) {
      submitBtn.disabled = loading;
      submitBtn.querySelector("span:last-child").textContent = loading
        ? "Scanning repository..."
        : "Analyze Repository";
    }
    if (skeleton) {
      skeleton.classList.toggle("is-visible", loading);
    }
  }

  async function runScan(pathVal, labelVal) {
    const trimmed = (pathVal || "").trim();
    if (!trimmed) {
      setError("Please enter a local repository or folder path.");
      if (pathInput) pathInput.focus();
      return;
    }

    setError("");
    setLoading(true);

    try {
      const response = await fetch("/api/scan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          path: trimmed,
          label: (labelVal || "").trim() || null,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        setLoading(false);
        const msg = data.error || "Unable to scan the provided directory.";
        setError(msg);
        window.RepoHealthUI.showToast("Scan failed", msg, "error");
        return;
      }

      window.RepoHealthUI.showToast(
        "Scan complete",
        `Opening report for ${data.scan.repo_name}...`,
        "success"
      );
      window.location.href = `/scans/${data.scan_id}`;
    } catch (_err) {
      setLoading(false);
      setError("Could not connect to the local Flask server.");
      window.RepoHealthUI.showToast("Connection error", "Failed to reach /api/scan.", "error");
    }
  }

  if (form) {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      runScan(pathInput ? pathInput.value : "", labelInput ? labelInput.value : "");
    });
  }

  if (pathInput) {
    pathInput.addEventListener("input", () => setError(""));
  }

  document.querySelectorAll(".js-fill-path").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.getAttribute("data-path") || "";
      if (pathInput) {
        pathInput.value = target;
        pathInput.focus();
        setError("");
      }
    });
  });

  document.querySelectorAll(".js-instant-scan").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.getAttribute("data-path") || "";
      if (pathInput) pathInput.value = target;
      runScan(target, labelInput ? labelInput.value : "");
    });
  });
})();
