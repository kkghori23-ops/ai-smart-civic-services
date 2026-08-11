function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

const API_BASE = "";
const CHART_COLORS = ["#5b4fcf", "#f5a623", "#ef6c3a", "#d63447", "#4caf50", "#3f7fbf", "#8e6fd6"];
let categoryChartInstance, priorityChartInstance, statusChartInstance, trendChartInstance;

async function apiFetch(url, opts = {}) {
  const res = await fetch(url, opts);
  if (res.status === 401) {
    window.location.href = "/login";
    return null;
  }
  return res;
}

async function loadStatistics() {
  const res = await apiFetch(`${API_BASE}/api/statistics`);
  if (!res) return;
  const stats = await res.json();

  const statGrid = document.getElementById("statGrid");
  if (!stats.total) {
    statGrid.innerHTML = `<div class="stat-box"><div class="num">0</div><div class="label">No complaints yet</div></div>`;
    return;
  }

  statGrid.innerHTML = `
    <div class="stat-box"><div class="num">${stats.total}</div><div class="label">Total Complaints</div></div>
    <div class="stat-box"><div class="num">${escapeHtml(stats.most_common_category)}</div><div class="label">Top Category</div></div>
    <div class="stat-box"><div class="num">${escapeHtml(stats.most_common_priority)}</div><div class="label">Most Common Priority</div></div>
    <div class="stat-box"><div class="num">${stats.priority_numeric_stats.mean}</div><div class="label">Avg Priority Score (1-4)</div></div>
    <div class="stat-box"><div class="num">${stats.priority_numeric_stats.std_dev}</div><div class="label">Priority Std. Dev.</div></div>
  `;

  renderChart("categoryChart", "categoryChartInstance", "Complaints by Category", stats.category_distribution, "bar");
  renderChart("priorityChart", "priorityChartInstance", "Complaints by Priority", stats.priority_distribution, "doughnut");
  renderChart("statusChart", "statusChartInstance", "Complaints by Status", stats.status_distribution, "pie");
  renderTrendChart(stats.daily_trend || {});
}

function renderChart(canvasId, instanceVarName, label, dataObj, type) {
  const ctx = document.getElementById(canvasId).getContext("2d");
  const labels = Object.keys(dataObj);
  const values = Object.values(dataObj);

  if (window[instanceVarName]) window[instanceVarName].destroy();

  window[instanceVarName] = new Chart(ctx, {
    type,
    data: {
      labels,
      datasets: [{ label, data: values, backgroundColor: CHART_COLORS, borderRadius: type === "bar" ? 6 : 0 }],
    },
    options: {
      responsive: true,
      plugins: { title: { display: true, text: label, font: { family: "Poppins" } } },
    },
  });
}

function renderTrendChart(dailyTrend) {
  const ctx = document.getElementById("trendChart").getContext("2d");
  const labels = Object.keys(dailyTrend);
  const values = Object.values(dailyTrend);

  if (trendChartInstance) trendChartInstance.destroy();

  trendChartInstance = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [{
        label: "Complaints per Day",
        data: values,
        borderColor: "#5b4fcf",
        backgroundColor: "rgba(91,79,207,0.15)",
        tension: 0.35,
        fill: true,
        pointBackgroundColor: "#5b4fcf",
      }],
    },
    options: {
      responsive: true,
      plugins: { title: { display: true, text: "Complaint Trend Over Time", font: { family: "Poppins" } }, legend: { display: false } },
      scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
    },
  });
}

async function loadComplaints(filters = {}) {
  const params = new URLSearchParams(filters);
  const res = await apiFetch(`${API_BASE}/api/complaints?${params.toString()}`);
  if (!res) return;
  const complaints = await res.json();

  const tbody = document.getElementById("complaintsBody");
  tbody.innerHTML = "";

  const categorySelect = document.getElementById("filterCategory");
  const existingCategories = new Set([...categorySelect.options].map(o => o.value));

  complaints.forEach((c) => {
    if (!existingCategories.has(c.category)) {
      const opt = document.createElement("option");
      opt.value = c.category;
      opt.textContent = c.category;
      categorySelect.appendChild(opt);
      existingCategories.add(c.category);
    }

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${escapeHtml(c.complaint_id)}</td>
      <td>${escapeHtml(c.description.slice(0, 55))}${c.description.length > 55 ? "..." : ""}</td>
      <td>${escapeHtml(c.category)}</td>
      <td><span class="badge ${c.priority}">${escapeHtml(c.priority)}</span></td>
      <td>${escapeHtml(c.location)}</td>
      <td>${escapeHtml(c.date)}</td>
      <td>${escapeHtml(c.assigned_department)}</td>
      <td>
        <select class="status-select" data-id="${c.complaint_id}">
          ${["Open", "Assigned", "In Progress", "Resolved"].map(
            (s) => `<option value="${s}" ${s === c.status ? "selected" : ""}>${s}</option>`
          ).join("")}
        </select>
      </td>
      <td class="action-cell">
        <button class="save-status" data-id="${c.complaint_id}">Save</button>
        <button class="delete-btn" data-id="${c.complaint_id}">Delete</button>
      </td>
    `;
    tbody.appendChild(tr);
  });

  document.querySelectorAll(".save-status").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      const id = e.target.dataset.id;
      const select = document.querySelector(`.status-select[data-id="${id}"]`);
      await apiFetch(`${API_BASE}/api/complaints/${id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: select.value }),
      });
      loadStatistics();
    });
  });

  document.querySelectorAll(".delete-btn").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      const id = e.target.dataset.id;
      if (!confirm("Delete this complaint permanently?")) return;
      await apiFetch(`${API_BASE}/api/complaints/${id}`, { method: "DELETE" });
      loadStatistics();
      loadComplaints(currentFilters());
    });
  });
}

function currentFilters() {
  return {
    category: document.getElementById("filterCategory").value,
    priority: document.getElementById("filterPriority").value,
    status: document.getElementById("filterStatus").value,
    search: document.getElementById("searchBox").value,
  };
}

document.getElementById("applyFilters").addEventListener("click", () => loadComplaints(currentFilters()));
document.getElementById("searchBox").addEventListener("keydown", (e) => {
  if (e.key === "Enter") loadComplaints(currentFilters());
});

document.getElementById("clearFilters").addEventListener("click", () => {
  document.getElementById("filterCategory").value = "";
  document.getElementById("filterPriority").value = "";
  document.getElementById("filterStatus").value = "";
  document.getElementById("searchBox").value = "";
  loadComplaints();
});

document.getElementById("exportBtn").addEventListener("click", () => {
  window.location.href = `${API_BASE}/api/complaints/export`;
});

document.getElementById("logoutLink").addEventListener("click", async (e) => {
  e.preventDefault();
  await fetch(`${API_BASE}/api/logout`, { method: "POST" });
  window.location.href = "/login";
});

loadStatistics();
loadComplaints();
