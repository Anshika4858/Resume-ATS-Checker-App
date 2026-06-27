/* Vanilla JS frontend for Flask ATS API */

const els = {
  file: document.getElementById("resumeFile"),
  fileMeta: document.getElementById("fileMeta"),
  jd: document.getElementById("jobDescription"),
  analyze: document.getElementById("analyzeBtn"),
  reset: document.getElementById("resetBtn"),
  download: document.getElementById("downloadBtn"),
  spinner: document.getElementById("spinner"),
  error: document.getElementById("errorBox"),
  empty: document.getElementById("emptyState"),
  results: document.getElementById("results"),
  scoreValue: document.getElementById("scoreValue"),
  progressFill: document.getElementById("progressFill"),
  keywords: document.getElementById("keywords"),
  keywordsEmpty: document.getElementById("keywordsEmpty"),
  suggestions: document.getElementById("suggestions"),
  roleBadge: document.getElementById("roleBadge"),
  skills: document.getElementById("skills"),
  aiSuggestions: document.getElementById("aiSuggestions"),
  highlightedResume: document.getElementById("highlightedResume"),
  extractedText: document.getElementById("extractedText"),
};

function show(el) {
  el.classList.remove("hidden");
}

function hide(el) {
  el.classList.add("hidden");
}

function setLoading(isLoading) {
  if (isLoading) show(els.spinner);
  else hide(els.spinner);
  els.analyze.disabled = isLoading;
  els.reset.disabled = isLoading;
  els.file.disabled = isLoading;
  els.jd.disabled = isLoading;
}

function setError(message) {
  if (!message) {
    hide(els.error);
    els.error.textContent = "";
    return;
  }
  els.error.textContent = message;
  show(els.error);
}

function clamp(n, min, max) {
  return Math.max(min, Math.min(max, n));
}

function formatScore(score) {
  if (typeof score !== "number" || Number.isNaN(score)) return "—";
  return `${score.toFixed(2)}%`;
}

function renderKeywords(keywords) {
  els.keywords.innerHTML = "";
  const list = Array.isArray(keywords) ? keywords : [];

  if (list.length === 0) {
    show(els.keywordsEmpty);
    return;
  }
  hide(els.keywordsEmpty);

  for (const kw of list) {
    const chip = document.createElement("div");
    chip.className = "chip";
    const dot = document.createElement("span");
    dot.className = "dot";
    const text = document.createElement("span");
    text.textContent = String(kw);
    chip.appendChild(dot);
    chip.appendChild(text);
    els.keywords.appendChild(chip);
  }
}

function renderSuggestions(suggestions) {
  els.suggestions.innerHTML = "";
  const list = Array.isArray(suggestions) ? suggestions : [];
  for (const s of list) {
    const li = document.createElement("li");
    li.textContent = String(s);
    els.suggestions.appendChild(li);
  }
}

function renderAISuggestions(suggestions) {
  els.aiSuggestions.innerHTML = "";
  const list = Array.isArray(suggestions) ? suggestions : [];
  for (const s of list) {
    const li = document.createElement("li");
    li.textContent = String(s);
    els.aiSuggestions.appendChild(li);
  }
}

function renderRole(role) {
  if (typeof role !== "string" || !role.trim()) {
    hide(els.roleBadge);
    els.roleBadge.textContent = "";
    return;
  }
  els.roleBadge.textContent = role;
  show(els.roleBadge);
}

function renderSkillMatches(skillMatches) {
  els.skills.innerHTML = "";
  const list = Array.isArray(skillMatches) ? skillMatches : [];
  for (const item of list.slice(0, 20)) {
    const name = item && item.skill ? String(item.skill) : "";
    const pct = typeof item.match_percent === "number" ? item.match_percent : Number(item.match_percent || 0);
    const row = document.createElement("div");
    row.className = "skill";

    const left = document.createElement("div");
    left.className = "skill-name";
    left.textContent = name;

    const right = document.createElement("div");
    right.className = "skill-right";
    const bar = document.createElement("div");
    bar.className = "skill-bar";
    const fill = document.createElement("span");
    fill.style.width = `${clamp(pct || 0, 0, 100)}%`;
    bar.appendChild(fill);

    const label = document.createElement("div");
    label.className = "skill-pct";
    label.textContent = `${Math.round(clamp(pct || 0, 0, 100))}%`;

    right.appendChild(bar);
    right.appendChild(label);

    row.appendChild(left);
    row.appendChild(right);
    els.skills.appendChild(row);
  }
}

function renderResults(payload) {
  hide(els.empty);
  show(els.results);

  const score = typeof payload.ats_score === "number" ? payload.ats_score : payload.score;
  const width = clamp(Number(score) || 0, 0, 100);
  els.scoreValue.textContent = formatScore(Number(score));
  els.progressFill.style.width = `${width}%`;

  renderKeywords(payload.missing_keywords);
  renderSuggestions(payload.suggestions);
  renderRole(payload.detected_role);
  renderSkillMatches(payload.skill_matches);
  renderAISuggestions(payload.ai_suggestions);

  const highlighted = typeof payload.highlighted_resume_html === "string" ? payload.highlighted_resume_html : "";
  els.highlightedResume.innerHTML = highlighted || "";

  els.extractedText.textContent = typeof payload.extracted_text === "string" ? payload.extracted_text : "";
}

async function postUpload(file, jobDescription) {
  const form = new FormData();
  form.append("file", file);
  form.append("job_description", jobDescription);

  const res = await fetch("/api/upload", {
    method: "POST",
    body: form,
  });

  const contentType = res.headers.get("content-type") || "";
  const data = contentType.includes("application/json") ? await res.json() : null;

  if (!res.ok) {
    const msg = data && data.error ? data.error : `Request failed (${res.status})`;
    throw new Error(msg);
  }
  return data;
}

function resetUI() {
  els.file.value = "";
  els.jd.value = "";
  els.fileMeta.textContent = "No file selected";
  setError("");
  hide(els.results);
  show(els.empty);
  els.progressFill.style.width = "0%";
  els.scoreValue.textContent = "—";
  els.keywords.innerHTML = "";
  els.suggestions.innerHTML = "";
  els.aiSuggestions.innerHTML = "";
  els.skills.innerHTML = "";
  els.highlightedResume.innerHTML = "";
  renderRole("");
  els.extractedText.textContent = "";
}

els.file.addEventListener("change", () => {
  const f = els.file.files && els.file.files[0];
  if (!f) {
    els.fileMeta.textContent = "No file selected";
    return;
  }
  els.fileMeta.textContent = `${f.name} • ${(f.size / 1024).toFixed(1)} KB`;
});

els.reset.addEventListener("click", resetUI);

els.analyze.addEventListener("click", async () => {
  setError("");
  const f = els.file.files && els.file.files[0];
  const jd = (els.jd.value || "").trim();

  if (!f) {
    setError("Please upload a PDF resume.");
    return;
  }
  if (f.type !== "application/pdf") {
    setError("Please upload a PDF file (application/pdf).");
    return;
  }
  if (!jd) {
    setError("Please paste the job description.");
    return;
  }

  setLoading(true);
  try {
    const payload = await postUpload(f, jd);
    renderResults(payload);

    // Enable download once we have improved text
    els.download.disabled = !(payload && typeof payload.improved_resume_text === "string" && payload.improved_resume_text.length > 0);
    els.download.onclick = () => downloadText(payload.improved_resume_text, "improved_resume.txt");
  } catch (err) {
    setError(err instanceof Error ? err.message : "Something went wrong.");
  } finally {
    setLoading(false);
  }
});

function downloadText(text, filename) {
  const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

resetUI();

