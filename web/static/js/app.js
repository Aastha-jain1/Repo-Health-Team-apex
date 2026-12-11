(function () {
  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function showToast(title, message, type) {
    const stack = document.getElementById("toast-stack");
    if (!stack) return;

    const kind = type || "info";
    const iconName =
      kind === "success"
        ? "check-circle"
        : kind === "error"
        ? "alert-triangle"
        : "info";

    const toast = document.createElement("div");
    toast.className = `toast is-${kind}`;
    toast.innerHTML = `
      <span class="toast-icon"><span data-icon="${iconName}"></span></span>
      <div class="toast-body">
        <div class="toast-title">${escapeHtml(title)}</div>
        ${message ? `<div class="toast-msg">${escapeHtml(message)}</div>` : ""}
      </div>
    `;
    stack.appendChild(toast);
    if (window.renderIcons) window.renderIcons(toast);

    setTimeout(() => {
      toast.style.opacity = "0";
      toast.style.transform = "translateY(6px)";
      toast.style.transition = "all 0.2s ease";
      setTimeout(() => toast.remove(), 220);
    }, 3800);
  }

  async function copyToClipboard(text, label) {
    try {
      await navigator.clipboard.writeText(text);
      showToast("Copied to clipboard", label || "Content copied.", "success");
    } catch (_err) {
      showToast("Copy unavailable", "Your browser blocked clipboard access.", "error");
    }
  }

  function animateScoreRings(root) {
    const scope = root || document;
    scope.querySelectorAll(".score-ring-fill[data-score]").forEach((circle) => {
      const score = Math.max(0, Math.min(100, Number(circle.dataset.score || 0)));
      const radius = Number(circle.getAttribute("r") || 46);
      const circumference = 2 * Math.PI * radius;
      circle.style.strokeDasharray = `${circumference}`;
      circle.style.strokeDashoffset = `${circumference}`;
      requestAnimationFrame(() => {
        const offset = circumference - (score / 100) * circumference;
        circle.style.strokeDashoffset = `${offset}`;
      });
    });
  }

  function bindFindingsAccordion(root) {
    const scope = root || document;
    scope.querySelectorAll(".finding-summary-btn").forEach((btn) => {
      if (btn.dataset.bound === "1") return;
      btn.dataset.bound = "1";
      btn.addEventListener("click", () => {
        const card = btn.closest(".finding-card");
        if (!card) return;
        const isOpen = card.classList.toggle("is-open");
        btn.setAttribute("aria-expanded", isOpen ? "true" : "false");
      });
    });
  }

  function bindMobileNav() {
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebar-overlay");
    const toggleBtn = document.getElementById("mobile-menu-btn");
    if (!sidebar || !overlay || !toggleBtn) return;

    function closeMenu() {
      sidebar.classList.remove("is-open");
      overlay.classList.remove("is-open");
    }

    toggleBtn.addEventListener("click", () => {
      const open = sidebar.classList.toggle("is-open");
      overlay.classList.toggle("is-open", open);
    });
    overlay.addEventListener("click", closeMenu);
  }

  function badgeClassForSeverity(severity) {
    if (severity === "critical") return "badge-critical";
    if (severity === "high") return "badge-high";
    if (severity === "medium") return "badge-primary";
    return "badge-neutral";
  }

  function badgeClassForTone(tone) {
    if (tone === "success") return "badge-success";
    if (tone === "critical") return "badge-critical";
    if (tone === "warning") return "badge-warning";
    return "badge-primary";
  }

  function bindThemeToggle() {
    const btn = document.getElementById("theme-toggle-btn");
    if (!btn) return;
    const label = btn.querySelector(".theme-toggle-label");

    function applyTheme(theme, notify) {
      const isDark = theme === "dark";
      if (isDark) {
        document.documentElement.setAttribute("data-theme", "dark");
      } else {
        document.documentElement.removeAttribute("data-theme");
      }
      if (label) {
        label.textContent = isDark ? "Light" : "Dark";
      }
      btn.setAttribute("aria-pressed", isDark ? "true" : "false");
      try {
        localStorage.setItem("repohealth_theme", isDark ? "dark" : "light");
      } catch (_e) {}
      if (notify) {
        showToast("Theme updated", isDark ? "Dark mode enabled." : "Light mode enabled.", "info");
      }
    }

    let saved = "light";
    try {
      saved = localStorage.getItem("repohealth_theme") || "light";
    } catch (_e) {}
    applyTheme(saved, false);

    btn.addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next, true);
    });
  }

  function bindPalettePicker() {
    const swatches = document.querySelectorAll(".palette-swatch[data-palette]");
    if (!swatches.length) return;

    function applyPalette(name, notify) {
      const palette = name || "indigo";
      if (palette === "indigo") {
        document.documentElement.removeAttribute("data-palette");
      } else {
        document.documentElement.setAttribute("data-palette", palette);
      }
      swatches.forEach((btn) => {
        btn.classList.toggle("is-active", btn.dataset.palette === palette);
      });
      try {
        localStorage.setItem("repohealth_palette", palette);
      } catch (_e) {}
      if (notify) {
        const label = palette.charAt(0).toUpperCase() + palette.slice(1);
        showToast("Theme updated", `Switched accent palette to ${label}.`, "info");
      }
    }

    let saved = "indigo";
    try {
      saved = localStorage.getItem("repohealth_palette") || "indigo";
    } catch (_e) {}
    applyPalette(saved, false);

    swatches.forEach((btn) => {
      btn.addEventListener("click", () => applyPalette(btn.dataset.palette, true));
    });
  }

  window.RepoHealthUI = {
    escapeHtml,
    showToast,
    copyToClipboard,
    animateScoreRings,
    bindFindingsAccordion,
    badgeClassForSeverity,
    badgeClassForTone,
  };

  document.addEventListener("DOMContentLoaded", () => {
    if (window.renderIcons) window.renderIcons(document);
    bindMobileNav();
    bindThemeToggle();
    bindPalettePicker();
    animateScoreRings(document);
    bindFindingsAccordion(document);
  });
})();
