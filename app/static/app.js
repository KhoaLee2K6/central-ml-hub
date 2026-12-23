(() => {
  const PROJECTS = window.__PROJECTS__ || [];
  const toastEl = document.getElementById("toast");
  const modalEl = document.getElementById("detailModal");
  const onlineStatEl = document.getElementById("onlineStat");

  let toastTimer = null;
  let activeModalUrl = "";

  function showToast(message) {
    toastEl.textContent = message;
    toastEl.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("is-visible"), 2800);
  }

  // Theme toggle (Light / Dark)
  const themeBtn = document.getElementById("btnThemeToggle");
  function applyTheme(theme) {
    if (theme === "dark") {
      document.documentElement.setAttribute("data-theme", "dark");
      themeBtn.textContent = "Chế độ sáng";
    } else {
      document.documentElement.removeAttribute("data-theme");
      themeBtn.textContent = "Chế độ tối";
    }
    try { localStorage.setItem("central_hub_theme", theme); } catch (_) {}
  }

  const savedTheme = (() => {
    try { return localStorage.getItem("central_hub_theme") || "light"; } catch (_) { return "light"; }
  })();
  applyTheme(savedTheme);

  themeBtn.addEventListener("click", () => {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    applyTheme(isDark ? "light" : "dark");
  });

  // Category filter
  document.querySelectorAll(".filter-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".filter-btn").forEach(b => {
        b.classList.remove("is-active");
        b.setAttribute("aria-selected", "false");
      });
      btn.classList.add("is-active");
      btn.setAttribute("aria-selected", "true");
      const filter = btn.getAttribute("data-filter");
      document.querySelectorAll(".project-card").forEach(card => {
        const cat = card.getAttribute("data-category");
        card.style.display = (filter === "all" || cat === filter) ? "" : "none";
      });
    });
  });

  // Status badge updater
  function setProjectStatus(id, state, label) {
    const pill = document.getElementById(`status-${id}`);
    if (!pill) return;
    pill.classList.remove("is-online", "is-waking");
    if (state === "online") pill.classList.add("is-online");
    if (state === "waking") pill.classList.add("is-waking");
    const txt = pill.querySelector(".status-text");
    if (txt) txt.textContent = label;
  }

  function applyStatusBatch(data) {
    if (!data || !Array.isArray(data.services)) return;
    data.services.forEach(svc => {
      if (svc.status === "online") {
        setProjectStatus(svc.id, "online", `Online · ${svc.latency_ms}ms`);
      } else {
        setProjectStatus(svc.id, "waking", "Đang đánh thức");
      }
    });
    onlineStatEl.textContent = `${data.online_count}/${data.total}`;
  }

  // Server-side parallel status check (/api/status)
  const btnCheck = document.getElementById("btnCheckStatus");
  async function checkAllStatuses() {
    btnCheck.disabled = true;
    btnCheck.textContent = "Đang kiểm tra...";
    PROJECTS.forEach(p => setProjectStatus(p.id, "waking", "Đang kiểm tra..."));
    try {
      const resp = await fetch("/api/status");
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      const data = await resp.json();
      applyStatusBatch(data);
      showToast(`Đã kiểm tra xong: ${data.online_count}/${data.total} dịch vụ đang hoạt động.`);
    } catch (_) {
      showToast("Không thể kiểm tra trạng thái lúc này.");
    } finally {
      btnCheck.disabled = false;
      btnCheck.textContent = "Kiểm tra trạng thái";
    }
  }
  btnCheck.addEventListener("click", checkAllStatuses);

  // Wake all services (/api/wake/all)
  const btnWakeAll = document.getElementById("btnWakeAll");
  btnWakeAll.addEventListener("click", async () => {
    btnWakeAll.disabled = true;
    btnWakeAll.textContent = "Đang đánh thức...";
    PROJECTS.forEach(p => setProjectStatus(p.id, "waking", "Đang đánh thức..."));
    showToast("Đang gửi tín hiệu đánh thức đồng thời 4 dịch vụ Render...");
    try {
      const resp = await fetch("/api/wake/all", { method: "POST" });
      const data = await resp.json();
      applyStatusBatch(data);
      showToast(`Hoàn tất đánh thức: ${data.online_count}/${data.total} dịch vụ sẵn sàng!`);
    } catch (_) {
      showToast("Đã gửi tín hiệu đánh thức — vui lòng thử lại sau vài giây.");
    } finally {
      btnWakeAll.disabled = false;
      btnWakeAll.textContent = "Đánh thức 4 dịch vụ";
    }
  });

  // Wake individual service
  document.querySelectorAll("[data-wake-one]").forEach(btn => {
    btn.addEventListener("click", async () => {
      const id = btn.getAttribute("data-wake-one");
      btn.disabled = true;
      setProjectStatus(id, "waking", "Đang đánh thức...");
      try {
        const resp = await fetch(`/api/wake/${id}`, { method: "POST" });
        const svc = await resp.json();
        if (svc.status === "online") {
          setProjectStatus(id, "online", `Online · ${svc.latency_ms}ms`);
          showToast(`${id.toUpperCase()} đã sẵn sàng (${svc.latency_ms}ms)!`);
        } else {
          setProjectStatus(id, "waking", "Đang khởi động");
          showToast(`${id.toUpperCase()} đang khởi động nguội trên Render Free...`);
        }
      } catch (_) {
        setProjectStatus(id, "waking", "Đang thử lại");
      } finally {
        btn.disabled = false;
      }
    });
  });

  // Detail modal
  function openModal(projectId) {
    const p = PROJECTS.find(item => item.id === projectId);
    if (!p) return;
    activeModalUrl = p.url;
    document.getElementById("modalCode").textContent = `${p.code} · ${p.category_label}`;
    document.getElementById("modalTitle").textContent = p.title;
    document.getElementById("modalSummary").textContent = p.summary;
    document.getElementById("modalAlgo").textContent = `${p.algorithm} (${p.dataset})`;
    document.getElementById("modalIO").textContent = `${p.input_desc} → ${p.output_desc}`;
    document.getElementById("modalUrl").textContent = p.url;
    document.getElementById("modalOpenLink").href = p.url;
    document.getElementById("modalDocsLink").href = `${p.url}/docs`;
    document.getElementById("modalHighlights").innerHTML = p.highlights
      .map(item => `<li>${item}</li>`)
      .join("");
    modalEl.classList.add("is-open");
  }

  function closeModal() {
    modalEl.classList.remove("is-open");
  }

  document.querySelectorAll("[data-open-detail]").forEach(btn => {
    btn.addEventListener("click", () => openModal(btn.getAttribute("data-open-detail")));
  });
  document.getElementById("btnCloseModal").addEventListener("click", closeModal);
  modalEl.addEventListener("click", e => {
    if (e.target === modalEl) closeModal();
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") closeModal();
  });

  document.getElementById("modalCopyBtn").addEventListener("click", async () => {
    if (!activeModalUrl) return;
    try {
      await navigator.clipboard.writeText(activeModalUrl);
      showToast("Đã sao chép: " + activeModalUrl);
    } catch (_) {
      showToast("URL: " + activeModalUrl);
    }
  });
})();
