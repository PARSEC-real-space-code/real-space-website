document.addEventListener("DOMContentLoaded", () => {
  // Mobile nav toggle
  const navToggle = document.querySelector(".nav-toggle");
  const siteNav = document.querySelector(".site-nav");
  if (navToggle && siteNav) {
    navToggle.addEventListener("click", () => {
      const open = siteNav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // Publications filter + BibTeX toggle/copy
  const pubSearch = document.getElementById("pub-search");
  const pubYear = document.getElementById("pub-year");
  const pubType = document.getElementById("pub-type");
  const pubCount = document.getElementById("pub-count");
  const pubItems = Array.from(document.querySelectorAll(".pub-item"));

  if (pubItems.length > 0) {
    const updatePubs = () => {
      const q = (pubSearch?.value || "").trim().toLowerCase();
      const y = pubYear?.value || "";
      const t = pubType?.value || "";
      let shown = 0;

      for (const el of pubItems) {
        const matchYear = !y || el.dataset.year === y;
        const matchType = !t || el.dataset.type === t;
        const matchQuery = !q || (el.dataset.search || "").includes(q);
        const visible = matchYear && matchType && matchQuery;
        el.hidden = !visible;
        if (visible) shown += 1;
      }

      if (pubCount) {
        pubCount.textContent = `Showing ${shown} of ${pubItems.length} publications`;
      }
    };

    pubSearch?.addEventListener("input", updatePubs);
    pubYear?.addEventListener("change", updatePubs);
    pubType?.addEventListener("change", updatePubs);
    updatePubs();

    document.addEventListener("click", async (ev) => {
      const toggleBtn = ev.target.closest("[data-bib-toggle]");
      if (!toggleBtn) return;

      const targetId = toggleBtn.getAttribute("data-bib-toggle");
      const box = document.getElementById(targetId);
      if (!box) return;

      if (toggleBtn._copyTimer) {
        clearTimeout(toggleBtn._copyTimer);
        toggleBtn._copyTimer = null;
      }

      const nowHidden = !box.hidden;
      box.hidden = nowHidden;
      toggleBtn.setAttribute("aria-expanded", nowHidden ? "false" : "true");

      if (nowHidden) {
        toggleBtn.textContent = "BibTeX";
        return;
      }

      toggleBtn.textContent = "Hide BibTeX";
      const pre = box.querySelector("pre");
      if (pre && navigator.clipboard) {
        try {
          await navigator.clipboard.writeText(pre.textContent || "");
          if (!box.hidden) {
            toggleBtn.textContent = "Copied!";
            toggleBtn._copyTimer = setTimeout(() => {
              toggleBtn._copyTimer = null;
              toggleBtn.textContent = box.hidden ? "BibTeX" : "Hide BibTeX";
            }, 1500);
          }
        } catch (_) {
          // Ignore clipboard errors in restricted contexts
        }
      }
    });
  }

  // Pseudopotentials search
  const ppSearch = document.getElementById("pp-search");
  const ppCells = Array.from(document.querySelectorAll(".pt-cell[data-symbol]"));

  if (ppSearch && ppCells.length > 0) {
    ppSearch.addEventListener("input", () => {
      const q = ppSearch.value.trim().toLowerCase();
      for (const cell of ppCells) {
        if (!q) {
          cell.classList.remove("dimmed", "matched");
          continue;
        }
        const sym = (cell.dataset.symbol || "").toLowerCase();
        const name = (cell.dataset.name || "").toLowerCase();
        const hit = sym === q || sym.startsWith(q) || name.includes(q);
        cell.classList.toggle("matched", hit);
        cell.classList.toggle("dimmed", !hit);
      }
    });
  }
});
