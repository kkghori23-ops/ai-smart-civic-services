function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

const API_BASE = ""; // same origin since Flask serves the frontend too

const form = document.getElementById("complaintForm");
const resultBox = document.getElementById("resultBox");
const submitBtn = document.getElementById("submitBtn");

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const description = document.getElementById("description").value.trim();
  const location = document.getElementById("location").value.trim();

  if (!description || !location) return;

  submitBtn.disabled = true;
  submitBtn.textContent = "Analyzing with AI...";
  resultBox.classList.add("hidden");

  try {
    const res = await fetch(`${API_BASE}/api/complaints`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ description, location }),
    });
    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.error || "Something went wrong");
    }

    const ai = data.ai_result;
    const c = data.complaint;

    resultBox.innerHTML = `
      <strong>✅ Complaint submitted!</strong><br/>
      <br/>
      <b>Complaint ID:</b> ${c.complaint_id}<br/>
      <b>AI Category:</b> ${ai.category} (confidence ${(ai.confidence * 100).toFixed(0)}%)<br/>
      <b>AI Priority:</b> <span class="badge ${ai.priority}">${ai.priority}</span><br/>
      <b>Assigned Department:</b> ${c.assigned_department}<br/>
      <b>AI Summary:</b> ${escapeHtml(ai.summary)}<br/>
    `;
    resultBox.classList.remove("hidden");
    form.reset();
  } catch (err) {
    resultBox.innerHTML = `<strong>❌ Error:</strong> ${err.message}`;
    resultBox.classList.remove("hidden");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Submit Complaint";
  }
});
