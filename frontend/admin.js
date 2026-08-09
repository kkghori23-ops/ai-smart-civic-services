const API_BASE = "";
let categoryChartInstance, priorityChartInstance, statusChartInstance;

async function loadStatistics() {
  const res = await fetch(`${API_BASE}/api/statistics`);
  const stats = await res.json();

  const statGrid = document.getElementById("statGrid");
  if (!stats.total) {
    statGrid.innerHTML = `<div class="stat-box"><div class="num">0</div><div class="label">No complaints yet</div></div>`;
    return;
  }

  statGrid.innerHTML = `
    <div class="stat-box"><div class="num">${stats.total}</div><div class="label">Total Complaints</div></div>
    <div class="stat-box"><div class="num">${stats.most_common_category}</div><div class="label">Top Category</div></div>
    <div class="stat-box"><div class="num">${stats.most_common_priority}</div><div class="label">Most Common Priority</div></div>
    <div class="stat-box"><div class="num">${stats.priority_numeric_stats.mean}</div><div class="label">Avg Priority Score (1-4)</div></div>
    <div class="stat-box"><div class="num">${stats.priority_numeric_stats.std_dev}</div><div class="label">Priority Std. Dev.</div></div>
  `;

  renderChart("categoryChart", "categoryChartInstance", "Complaints by Category", stats.category_distribution, "bar");
  renderChart("priorityChart", "priorityChartInstance", "Complaints by Priority", stats.priority_distribution, "doughnut");
  renderChart("statusChart", "statusChartInstance", "Complaints by Status", stats.status_distribution, "pie");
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
      datasets: [{
        label,
        data: values,
        backgroundColor: ["#5b4fcf", "#f5a623", "#ef6c3a", "#d63447", "#4caf50", "#3f7fbf", "#8e6fd6"],
      }],
    },
    options: {
      responsive: true,
      plugins: { title: { display: true, text: label } },
    },
  });
}

async function loadComplaints(filters = {}) {
  const params = new URLSearchParams(filters);
  const res = await fetch(`${API_BASE}/api/complaints?${params.toString()}`);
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
      <td>${c.complaint_id}</td>
      <td>${c.description.slice(0, 60)}${c.description.length > 60 ? "..." : ""}</td>
      <td>${c.category}</td>
      <td><span class="badge ${c.priority}">${c.priority}</span></td>
      <td>${c.location}</td>
      <td>${c.date}</td>
      <td>${c.assigned_department}</td>
      <td>
        <select class="status-select" data-id="${c.complaint_id}">
          ${["Open", "Assigned", "In Progress", "Resolved"].map(
            (s) => `<option value="${s}" ${s === c.status ? "selected" : ""}>${s}</option>`
          ).join("")}
        </select>
      </td>
      <td><button class="save-status" data-id="${c.complaint_id}">Save</button></td>
    `;
    tbody.appendChild(tr);
  });

  document.querySelectorAll(".save-status").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      const id = e.target.dataset.id;
      const select = document.querySelector(`.status-select[data-id="${id}"]`);
      await fetch(`${API_BASE}/api/complaints/${id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: select.value }),
      });
      loadStatistics();
    });
  });
}

document.getElementById("applyFilters").addEventListener("click", () => {
  loadComplaints({
    category: document.getElementById("filterCategory").value,
    priority: document.getElementById("filterPriority").value,
    status: document.getElementById("filterStatus").value,
  });
});

document.getElementById("clearFilters").addEventListener("click", () => {
  document.getElementById("filterCategory").value = "";
  document.getElementById("filterPriority").value = "";
  document.getElementById("filterStatus").value = "";
  loadComplaints();
});

loadStatistics();
loadComplaints();
