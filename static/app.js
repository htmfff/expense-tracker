let token = localStorage.getItem("token");
let categories = [];

function el(id) { return document.getElementById(id); }

function show(view) {
  el("auth-view").classList.toggle("hidden", view !== "auth");
  el("app-view").classList.toggle("hidden", view !== "app");
}

function renderMsg(ok, text) {
  const m = el("auth-msg");
  m.className = "result " + (ok ? "ok" : "err");
  m.textContent = text;
  m.classList.remove("hidden");
}

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (token) headers["Authorization"] = "Bearer " + token;
  const res = await fetch("/api" + path, { ...options, headers });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Ошибка");
  return data;
}

// Auth
let mode = "login";
document.getElementById("tab-login").addEventListener("click", () => {
  mode = "login";
  el("tab-login").classList.add("active");
  el("tab-register").classList.remove("active");
  el("auth-submit").textContent = "Войти";
});
document.getElementById("tab-register").addEventListener("click", () => {
  mode = "register";
  el("tab-register").classList.add("active");
  el("tab-login").classList.remove("active");
  el("auth-submit").textContent = "Зарегистрироваться";
});

document.getElementById("auth-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const data = await api("/auth/" + mode, {
      method: "POST",
      body: JSON.stringify({
        email: el("auth-email").value,
        password: el("auth-password").value,
      }),
    });
    token = data.access_token;
    localStorage.setItem("token", token);
    el("auth-password").value = "";
    renderMsg(true, "Успешно!");
    el("auth-msg").classList.add("hidden");
    initApp();
  } catch (err) {
    renderMsg(false, err.message);
  }
});

document.getElementById("logout").addEventListener("click", () => {
  token = null;
  localStorage.removeItem("token");
  show("auth");
});

// App
async function initApp() {
  show("app");
  el("current-email").textContent = JSON.parse(atob(token.split(".")[1])).sub || "";
  await Promise.all([loadCategories(), loadSummary(), loadTransactions()]);
}

async function loadCategories() {
  categories = await api("/categories");
  const sel = el("tx-category");
  sel.innerHTML = categories
    .map((c) => `<option value="${c.id}" data-kind="${c.kind}">${c.name}</option>`)
    .join("");
}

document.getElementById("tx-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await api("/transactions", {
      method: "POST",
      body: JSON.stringify({
        amount: parseFloat(el("tx-amount").value),
        category_id: parseInt(el("tx-category").value) || null,
        note: el("tx-note").value.trim(),
      }),
    });
    el("tx-amount").value = "";
    el("tx-note").value = "";
    await Promise.all([loadSummary(), loadTransactions()]);
  } catch (err) {
    renderMsg(false, err.message);
  }
});

async function loadSummary() {
  const s = await api("/summary");
  el("s-expenses").textContent = s.total_expenses.toFixed(2);
  el("s-income").textContent = s.total_income.toFixed(2);
  el("s-balance").textContent = s.balance.toFixed(2);

  const catCtx = document.getElementById("chart-categories").getContext("2d");
  renderChart(catCtx, {
    type: "doughnut",
    data: {
      labels: Object.keys(s.by_category),
      datasets: [{ data: Object.values(s.by_category), backgroundColor: palette(12) }],
    },
    options: { plugins: { legend: { position: "right", labels: { boxWidth: 12 } } } },
  });

  const mCtx = document.getElementById("chart-monthly").getContext("2d");
  renderChart(mCtx, {
    type: "bar",
    data: {
      labels: s.monthly.map((m) => m.month),
      datasets: [{ label: "Сумма", data: s.monthly.map((m) => m.amount), backgroundColor: "#4f7cff" }],
    },
    options: {
      plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true, grid: { color: "#eef0f4" } } },
    },
  });
}

async function loadTransactions() {
  const txs = await api("/transactions");
  const body = el("tx-body");
  body.innerHTML = txs.map((t) => {
    const sign = t.category && t.category.kind === "income";
    return `
      <tr>
        <td>${new Date(t.created_at).toLocaleDateString("ru-RU")}</td>
        <td>${t.category ? t.category.name : "—"}</td>
        <td>${t.note || ""}</td>
        <td class="amount ${sign ? "pos" : "neg"}">${sign ? "+" : "−"}${t.amount.toFixed(2)}</td>
        <td><button class="small" data-id="${t.id}">×</button></td>
      </tr>`;
  }).join("") || `<tr><td colspan="5">Пока пусто.</td></tr>`;
}

el("tx-body").addEventListener("click", async (e) => {
  const btn = e.target.closest("button[data-id]");
  if (!btn) return;
  await api("/transactions/" + btn.dataset.id, { method: "DELETE" });
  await Promise.all([loadSummary(), loadTransactions()]);
});

let chartCache = {};
function renderChart(ctx, config) {
  if (chartCache[ctx.canvas.id]) chartCache[ctx.canvas.id].destroy();
  config.options = config.options || {};
  config.options.maintainAspectRatio = false;
  chartCache[ctx.canvas.id] = new Chart(ctx, config);
}

function palette(n) {
  const colors = ["#4f7cff","#10b981","#f59e0b","#ef4444","#8b5cf6","#06b6d4","#ec4899","#84cc16","#f97316","#14b8a6","#a855f7","#64748b"];
  return colors.slice(0, n);
}

if (token) initApp(); else show("auth");