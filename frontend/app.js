const API = window.location.protocol === "file:" ? "http://127.0.0.1:8000" : "";
const qs = (selector) => document.querySelector(selector);
const qsa = (selector) => [...document.querySelectorAll(selector)];

let selectedDomain = "Education";
let historyItems = [];
let currentOptimizedPrompt = "";
let toastTimer;

function showToast(message) {
  const toast = qs("#toast");
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 2800);
}

function navigateTo(viewName) {
  qsa(".view").forEach((view) => {
    const active = view.id === `${viewName}-view`;
    view.classList.toggle("active", active);
    view.hidden = !active;
  });
  qsa(".nav-item").forEach((item) => {
    const active = item.dataset.view === viewName;
    item.classList.toggle("active", active);
    if (active) item.setAttribute("aria-current", "page");
    else item.removeAttribute("aria-current");
  });
  if (viewName === "history") loadHistory();
}

function updatePromptCounts() {
  const prompt = qs("#rough-prompt").value;
  const words = prompt.trim() ? prompt.trim().split(/\s+/).length : 0;
  qs("#word-count").textContent = `${words} ${words === 1 ? "word" : "words"}`;
  qs("#char-count").textContent = `${prompt.length} chars`;
}

function showResult(data) {
  currentOptimizedPrompt = data.optimized_prompt || "";
  qs("#optimized-prompt").textContent = currentOptimizedPrompt;
  qs("#quality-score").textContent = `${data.optimized_score ?? data.score ?? 0}/100`;
  qs("#original-score").textContent = `${data.original_score ?? 0}/100`;
  qs("#detected-domain").textContent = data.detected_domain || data.domain || "General";

  const suggestions = Array.isArray(data.suggestions) ? data.suggestions : [];
  const list = qs("#suggestions-list");
  list.replaceChildren();
  suggestions.forEach((suggestion) => {
    const item = document.createElement("li");
    item.textContent = suggestion;
    list.appendChild(item);
  });
  qs("#suggestions-block").classList.toggle("hidden", suggestions.length === 0);
  qs("#result-card").classList.remove("hidden");
}

async function checkApiStatus() {
  const status = qs("#api-status");
  const label = status.querySelector("span");
  try {
    const response = await fetch(`${API}/health`);
    if (!response.ok) throw new Error(`Health check failed (${response.status})`);
    status.classList.remove("offline");
    status.classList.add("online");
    label.textContent = "API Online";
  } catch (error) {
    status.classList.remove("online");
    status.classList.add("offline");
    label.textContent = "API Offline";
    console.error("Could not reach PromptWiseAI API:", error);
  }
}

async function loadHistory() {
  const list = qs("#history-list");
  list.setAttribute("aria-busy", "true");
  try {
    const response = await fetch(`${API}/history`);
    if (!response.ok) throw new Error(`Could not load history (${response.status})`);
    const data = await response.json();
    historyItems = Array.isArray(data.items) ? data.items : [];
    qs("#history-count").textContent = String(historyItems.length);
    renderHistory();
  } catch (error) {
    list.replaceChildren();
    const message = document.createElement("p");
    message.className = "empty-state";
    message.textContent = error.message;
    list.appendChild(message);
    showToast(error.message);
  } finally {
    list.removeAttribute("aria-busy");
  }
}

function renderHistory() {
  const list = qs("#history-list");
  list.replaceChildren();
  if (historyItems.length === 0) {
    const empty = document.createElement("p");
    empty.className = "empty-state";
    empty.textContent = "No saved prompts yet. Optimize a prompt to see it here.";
    list.appendChild(empty);
    return;
  }

  historyItems.forEach((record) => {
    const article = document.createElement("article");
    article.className = "history-item";

    const header = document.createElement("div");
    header.className = "history-item-header";
    const tags = document.createElement("div");
    tags.className = "history-tags";
    [record.domain || "General", `Score ${record.score ?? 0}/100`].forEach((text) => {
      const tag = document.createElement("span");
      tag.className = "history-tag";
      tag.textContent = text;
      tags.appendChild(tag);
    });
    const date = document.createElement("time");
    date.className = "history-date";
    date.textContent = record.created_at || "";
    header.append(tags, date);

    const original = document.createElement("p");
    original.className = "history-prompt";
    original.textContent = record.original_prompt || "";
    const optimized = document.createElement("pre");
    optimized.className = "history-optimized";
    optimized.textContent = record.optimized_prompt || "";

    const actions = document.createElement("div");
    actions.className = "history-actions";
    const reopen = document.createElement("button");
    reopen.type = "button";
    reopen.className = "secondary-button";
    reopen.textContent = "Open in studio";
    reopen.addEventListener("click", () => openHistoryRecord(record));
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "secondary-button";
    remove.textContent = "Delete";
    remove.addEventListener("click", () => deleteHistoryRecord(record.id));
    actions.append(reopen, remove);

    article.append(header, original, optimized, actions);
    list.appendChild(article);
  });
}

function openHistoryRecord(record) {
  qs("#rough-prompt").value = record.original_prompt || "";
  updatePromptCounts();
  selectedDomain = record.domain || "General";
  updateDomainButtons();
  showResult({
    optimized_prompt: record.optimized_prompt,
    optimized_score: record.score,
    original_score: record.original_score,
    detected_domain: record.domain,
    suggestions: record.suggestions,
  });
  navigateTo("studio");
}

function updateDomainButtons() {
  qsa(".domain-chip").forEach((button) => {
    const selected = button.dataset.domain === selectedDomain;
    button.classList.toggle("selected", selected);
    button.setAttribute("aria-pressed", String(selected));
  });
}

async function deleteHistoryRecord(id) {
  try {
    const response = await fetch(`${API}/history/${encodeURIComponent(id)}`, { method: "DELETE" });
    if (!response.ok) throw new Error(`Could not delete history item (${response.status})`);
    await loadHistory();
    showToast("Prompt removed from history.");
  } catch (error) {
    showToast(error.message);
  }
}

qsa("[data-view]").forEach((control) => {
  control.addEventListener("click", (event) => {
    event.preventDefault();
    navigateTo(control.dataset.view);
  });
});

qsa(".domain-chip").forEach((button) => {
  button.addEventListener("click", () => {
    selectedDomain = button.dataset.domain;
    updateDomainButtons();
  });
});

qsa(".starter-chip").forEach((button) => {
  button.addEventListener("click", () => {
    qs("#rough-prompt").value = button.dataset.prompt;
    selectedDomain = button.dataset.domain;
    updateDomainButtons();
    updatePromptCounts();
    qs("#rough-prompt").focus();
  });
});

qs("#rough-prompt").addEventListener("input", updatePromptCounts);
qs("#clear-prompt").addEventListener("click", () => {
  qs("#rough-prompt").value = "";
  qs("#result-card").classList.add("hidden");
  updatePromptCounts();
  qs("#rough-prompt").focus();
});

qs("#prompt-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const prompt = qs("#rough-prompt").value.trim();
  if (!prompt) {
    qs("#rough-prompt").focus();
    showToast("Enter a question or topic to optimize.");
    return;
  }

  const button = qs("#optimize-button");
  button.disabled = true;
  button.querySelector("span").textContent = "Optimizing…";
  try {
    const response = await fetch(`${API}/optimize`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        prompt,
        domain: selectedDomain,
        student_level: qs("#study-level").value,
        output_style: qs("#output-style").value,
        save_to_history: true,
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = typeof data.detail === "string" ? data.detail : `Optimization failed (${response.status})`;
      throw new Error(detail);
    }
    showResult(data);
    await loadHistory();
    qs("#result-card").scrollIntoView({ behavior: "smooth", block: "nearest" });
    showToast("Your prompt is ready.");
  } catch (error) {
    showToast(error.message);
  } finally {
    button.disabled = false;
    button.querySelector("span").textContent = "Optimize Prompt";
  }
});

document.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
    event.preventDefault();
    qs("#prompt-form").requestSubmit();
  }
});

qs("#copy-prompt").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(currentOptimizedPrompt);
    showToast("Optimized prompt copied.");
  } catch (error) {
    showToast("Clipboard access failed. Select and copy the prompt text instead.");
  }
});

qs("#clear-history").addEventListener("click", async () => {
  if (historyItems.length === 0 || !window.confirm("Clear all saved prompt history?")) return;
  try {
    const response = await fetch(`${API}/history`, { method: "DELETE" });
    if (!response.ok) throw new Error(`Could not clear history (${response.status})`);
    await loadHistory();
    showToast("Prompt history cleared.");
  } catch (error) {
    showToast(error.message);
  }
});

const themeToggle = qs("#theme-toggle");
if (localStorage.getItem("promptwise-theme") === "dark") document.body.classList.add("dark");
themeToggle.addEventListener("click", () => {
  document.body.classList.toggle("dark");
  const darkMode = document.body.classList.contains("dark");
  localStorage.setItem("promptwise-theme", darkMode ? "dark" : "light");
  themeToggle.querySelector("span").textContent = darkMode ? "☀️" : "🌙";
  themeToggle.lastChild.textContent = darkMode ? " Light mode" : " Dark mode";
});
if (document.body.classList.contains("dark")) {
  themeToggle.querySelector("span").textContent = "☀️";
  themeToggle.lastChild.textContent = " Light mode";
}

updatePromptCounts();
checkApiStatus();
loadHistory();
