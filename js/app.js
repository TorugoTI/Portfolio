(function () {
  const data = window.PORTFOLIO_DATA;
  let currentLang = localStorage.getItem("vh_lang") || "pt";
  let currentTheme = localStorage.getItem("vh_theme") || "dark";
  let currentFilter = "all";

  const root = document.documentElement;
  const langBtn = document.getElementById("langToggle");
  const themeBtn = document.getElementById("themeToggle");
  const casesGrid = document.getElementById("casesGrid");
  const stackGrid = document.getElementById("stackGrid");
  const timelineEl = document.getElementById("timeline");
  const modal = document.getElementById("caseModal");
  const modalBody = document.getElementById("modalBody");
  const modalClose = document.getElementById("modalClose");
  const cvDownloadBtn = document.getElementById("cvDownloadBtn");
  const cvAltDownloadBtn = document.getElementById("cvAltDownloadBtn");

  function applyTheme(theme) {
    currentTheme = theme;
    root.setAttribute("data-theme", theme);
    localStorage.setItem("vh_theme", theme);
    themeBtn.textContent = theme === "dark" ? "☀" : "☾";
    themeBtn.setAttribute("aria-label", theme === "dark" ? "Mudar para modo claro" : "Mudar para modo escuro");
  }

  function applyTranslations() {
    const dict = data.i18n[currentLang];
    root.setAttribute("lang", currentLang === "pt" ? "pt-BR" : "en");
    langBtn.textContent = currentLang === "pt" ? "EN" : "PT";

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (dict[key]) el.innerHTML = dict[key];
    });

    if (currentLang === "pt") {
      cvDownloadBtn.href = "curriculos/Victor_Hugo_Pereira_Silva_Curriculo_PT.pdf";
      cvAltDownloadBtn.href = "curriculos/Victor_Hugo_Pereira_Silva_Resume_EN.pdf";
    } else {
      cvDownloadBtn.href = "curriculos/Victor_Hugo_Pereira_Silva_Resume_EN.pdf";
      cvAltDownloadBtn.href = "curriculos/Victor_Hugo_Pereira_Silva_Curriculo_PT.pdf";
    }
  }

  function renderCases() {
    const dict = data.i18n[currentLang];
    const items = currentFilter === "all"
      ? data.cases
      : data.cases.filter((c) => c.category === currentFilter);

    casesGrid.innerHTML = items.map((c) => {
      const demoLabel = c.demoType === "play" ? dict.btnPlay : (c.demoType === "sandbox" ? dict.btnSandbox : dict.btnDemo);
      const demoAttrs = c.demoType === "sandbox" ? "" : `target="_blank" rel="noopener noreferrer"`;
      const actionLink = c.demoUrl
        ? `<a class="btn btn-secondary" href="${c.demoUrl}" ${demoAttrs}>${demoLabel}</a>`
        : "";
      const appStoreLink = c.appStoreUrl
        ? `<a class="btn btn-secondary" href="${c.appStoreUrl}" target="_blank" rel="noopener noreferrer">${dict.btnAppStore}</a>`
        : "";

      return `
        <article class="case-card">
          <div class="case-top">
            <span class="badge ${c.badgeClass}">${c.badge[currentLang]}</span>
          </div>
          <h3>${c.title[currentLang]}</h3>
          <p class="case-summary">${c.summary[currentLang]}</p>
          <ul class="case-highlights">
            ${c.highlights[currentLang].map((h) => `<li>${h}</li>`).join("")}
          </ul>
          <div class="tag-row">
            ${c.tags.map((t) => `<span class="tag">${t}</span>`).join("")}
          </div>
          <div class="case-actions">
            <button type="button" class="btn btn-primary" data-open-case="${c.id}">${dict.btnDetails}</button>
            ${appStoreLink}
            ${actionLink}
          </div>
        </article>
      `;
    }).join("");

    casesGrid.querySelectorAll("[data-open-case]").forEach((btn) => {
      btn.addEventListener("click", () => openModal(btn.getAttribute("data-open-case")));
    });
  }

  function renderStack() {
    stackGrid.innerHTML = data.stack.map((group) => `
      <article class="stack-card">
        <h3>${group.title[currentLang]}</h3>
        <p>${group.desc[currentLang]}</p>
        <div class="tag-row">
          ${group.items.map((item) => `<span class="tag">${item}</span>`).join("")}
        </div>
      </article>
    `).join("");
  }

  function renderTimeline() {
    timelineEl.innerHTML = data.trajectory.map((item) => `
      <article class="timeline-item">
        <div class="timeline-head">
          <h3>${item.role[currentLang]}</h3>
          <span class="timeline-date">${item.date[currentLang]}</span>
        </div>
        <div class="timeline-org">${item.org[currentLang]}</div>
        <p>${item.desc[currentLang]}</p>
      </article>
    `).join("");
  }

  function openModal(caseId) {
    const c = data.cases.find((item) => item.id === caseId);
    if (!c) return;
    const dict = data.i18n[currentLang];

    const ndaHtml = c.ndaBanner
      ? `<div class="security-banner">${c.ndaBanner[currentLang]}</div>`
      : "";

    const externalButtons = [];
    if (c.appStoreUrl) {
      externalButtons.push(`<a class="btn btn-primary" href="${c.appStoreUrl}" target="_blank" rel="noopener noreferrer">${dict.btnAppStore}</a>`);
    }
    if (c.demoUrl) {
      const demoLabel = c.demoType === "play" ? dict.btnPlay : (c.demoType === "sandbox" ? dict.btnSandbox : dict.btnDemo);
      const demoAttrs = c.demoType === "sandbox" ? "" : `target="_blank" rel="noopener noreferrer"`;
      externalButtons.push(`<a class="btn ${c.appStoreUrl ? "btn-secondary" : "btn-primary"}" href="${c.demoUrl}" ${demoAttrs}>${demoLabel}</a>`);
    }
    const externalAction = externalButtons.length
      ? `<div style="margin-top: 18px; display: flex; flex-wrap: wrap; gap: 10px;">${externalButtons.join("")}</div>`
      : "";

    modalBody.innerHTML = `
      <span class="badge ${c.badgeClass}">${c.badge[currentLang]}</span>
      <h2 id="modalTitle" style="margin: 10px 0 6px; font-size: 1.38rem;">${c.title[currentLang]}</h2>
      <div class="tag-row" style="margin-top: 8px;">
        ${c.tags.map((t) => `<span class="tag">${t}</span>`).join("")}
      </div>
      ${ndaHtml}

      <div class="modal-section">
        <h4>${dict.modalProblem}</h4>
        <p style="margin: 0; color: var(--text-muted);">${c.modal.problem[currentLang]}</p>
      </div>

      <div class="modal-section">
        <h4>${dict.modalArch}</h4>
        <div class="diagram-wrap">${c.modal.diagramSvg}</div>
      </div>

      <div class="modal-section">
        <h4>${dict.modalDecisions}</h4>
        <ul class="decision-list">
          ${c.modal.decisions[currentLang].map((d) => `<li>${d}</li>`).join("")}
        </ul>
      </div>

      <div class="modal-section">
        <h4>${dict.modalResults}</h4>
        <p style="margin: 0; color: var(--text-muted);">${c.modal.results[currentLang]}</p>
      </div>

      ${externalAction}
    `;

    modal.hidden = false;
    document.body.style.overflow = "hidden";
    modalClose.focus();
  }

  function closeModal() {
    modal.hidden = true;
    document.body.style.overflow = "";
  }

  function renderAll() {
    applyTranslations();
    renderCases();
    renderStack();
    renderTimeline();
  }

  langBtn.addEventListener("click", () => {
    currentLang = currentLang === "pt" ? "en" : "pt";
    localStorage.setItem("vh_lang", currentLang);
    renderAll();
  });

  themeBtn.addEventListener("click", () => {
    applyTheme(currentTheme === "dark" ? "light" : "dark");
  });

  document.querySelectorAll(".filter-pill").forEach((pill) => {
    pill.addEventListener("click", () => {
      document.querySelectorAll(".filter-pill").forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
      currentFilter = pill.getAttribute("data-filter");
      renderCases();
    });
  });

  modalClose.addEventListener("click", closeModal);
  modal.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !modal.hidden) closeModal();
  });

  const yearEl = document.getElementById("yearNow");
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  applyTheme(currentTheme);
  renderAll();
})();
