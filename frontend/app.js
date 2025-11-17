const API_BASE = `${window.location.origin}/api`;

const profileForm = document.getElementById("profileForm");
const recommendationsEl = document.getElementById("recommendations");
const refreshBtn = document.getElementById("refreshBtn");
const loadJobsBtn = document.getElementById("loadJobsBtn");
const jobsListEl = document.getElementById("jobsList");
const pulseListEl = document.getElementById("pulseList");
const resumeTextInput = document.getElementById("resumeText");
const resumeFileInput = document.getElementById("resumeFile");
const resumeStatusEl = document.getElementById("resumeStatus");
const detectedSkillsEl = document.getElementById("detectedSkills");
const skillsInput = profileForm?.querySelector("input[name='skills']");

const spinner = `<div class="card">Crunching signals...</div>`;
const KNOWN_SKILLS = [
  "python",
  "pytorch",
  "tensorflow",
  "keras",
  "sklearn",
  "pandas",
  "numpy",
  "sql",
  "nosql",
  "spark",
  "airflow",
  "mlops",
  "docker",
  "kubernetes",
  "ci/cd",
  "aws",
  "gcp",
  "azure",
  "react",
  "node",
  "javascript",
  "typescript",
  "fastapi",
  "flask",
  "django",
  "tableau",
  "power bi",
  "computer vision",
  "nlp",
  "llm",
  "generative ai",
  "prompt engineering",
  "statistics",
  "data analysis",
  "product management",
];

const parseSkillList = (raw = "") =>
  raw
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);

const detectSkillsFromText = (text = "") => {
  const lower = text.toLowerCase();
  return KNOWN_SKILLS.filter((skill) => lower.includes(skill.toLowerCase()));
};

const updateDetectedSkills = (skills = []) => {
  if (!detectedSkillsEl) return;
  if (!skills.length) {
    detectedSkillsEl.innerHTML = "";
    detectedSkillsEl.style.display = "none";
    return;
  }
  detectedSkillsEl.style.display = "flex";
  detectedSkillsEl.innerHTML = skills
    .slice(0, 12)
    .map((skill) => `<span class="tag">${skill}</span>`)
    .join("");
};

const setResumeStatus = (message, isError = false) => {
  if (!resumeStatusEl) return;
  resumeStatusEl.textContent = message;
  resumeStatusEl.style.color = isError ? "#dc2626" : "";
};

const getFormPayload = () => {
  const data = new FormData(profileForm);
  const resumeText = (data.get("resume_text") || "").trim();
  return {
    name: data.get("name"),
    experience_years: parseFloat(data.get("experience_years") || 0),
    skills: parseSkillList(data.get("skills") || ""),
    preferred_role: data.get("preferred_role") || "",
    preferred_location: data.get("preferred_location") || "",
    salary_expectation: parseInt(data.get("salary_expectation") || 0, 10),
    remote_ok: profileForm.remote_ok.checked,
    resume_text: resumeText,
  };
};

const renderRecommendations = (matches = []) => {
  if (!matches.length) {
    recommendationsEl.innerHTML =
      '<div class="card">No matches yet. Try adding more skills.</div>';
    return;
  }

  recommendationsEl.innerHTML = matches
    .map(
      (job) => `
        <article class="card">
          <div class="match-pill">Match ${job.match_score}%</div>
          <h3>${job.title}</h3>
          <p>${job.company} • ${job.location}</p>
          <p>${job.description}</p>
          <div class="tags">
            ${(job.skills || "")
              .split(",")
              .slice(0, 4)
              .map((skill) => `<span class="tag">${skill.trim()}</span>`)
              .join("")}
          </div>
          <p><small>${job.explanation?.join(" • ") ?? ""}</small></p>
        </article>
      `
    )
    .join("");
};

const fetchRecommendations = async () => {
  const payload = getFormPayload();
  if (!payload.skills.length && !payload.resume_text) {
    recommendationsEl.innerHTML =
      '<div class="card">Add skills or upload/paste a resume first.</div>';
    return;
  }
  recommendationsEl.innerHTML = spinner;
  try {
    const response = await fetch(`${API_BASE}/recommendations`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    renderRecommendations(data.matches || []);
  } catch (error) {
    recommendationsEl.innerHTML =
      '<div class="card">Unable to fetch recommendations.</div>';
    console.error(error);
  }
};

const renderJobs = (jobs = []) => {
  if (!jobs.length) {
    jobsListEl.innerHTML = "<p>No jobs loaded.</p>";
    return;
  }
  jobsListEl.innerHTML = jobs
    .map(
      (job) => `
      <article class="job-row">
        <div>
          <strong>${job.title}</strong>
          <p>${job.company} • ${job.location} • ${job.work_mode}</p>
        </div>
        <div class="tags">
          ${(job.tags || "")
            .split(",")
            .filter(Boolean)
            .map((tag) => `<span class="tag">${tag.trim()}</span>`)
            .join("")}
        </div>
      </article>`
    )
    .join("");
};

const fetchJobs = async () => {
  jobsListEl.innerHTML = "<p>Loading jobs...</p>";
  try {
    const response = await fetch(`${API_BASE}/jobs`);
    const data = await response.json();
    window.__cachedJobs = data.jobs || [];
    renderJobs(window.__cachedJobs);
    buildPulse(window.__cachedJobs);
  } catch (error) {
    jobsListEl.innerHTML = "<p>Could not load jobs.</p>";
    console.error(error);
  }
};

const buildPulse = (jobs = []) => {
  if (!jobs.length) return;
  const highlights = jobs.slice(0, 4);
  pulseListEl.innerHTML = highlights
    .map((job) => `<li>${job.company} hiring ${job.title}</li>`)
    .join("");
};

profileForm.addEventListener("submit", (event) => {
  event.preventDefault();
  fetchRecommendations();
});

refreshBtn.addEventListener("click", fetchRecommendations);
loadJobsBtn.addEventListener("click", fetchJobs);

const hydrateSkillsFromResume = () => {
  if (!resumeTextInput) return;
  const text = resumeTextInput.value || "";
  setResumeStatus(
    text
      ? `Loaded ${text.length.toLocaleString()} characters`
      : "Optional. Files are read locally and sent as text only for matching."
  );
  const detected = detectSkillsFromText(text);
  updateDetectedSkills(detected);
  if (!skillsInput) return;
  if (!skillsInput.value.trim() && detected.length) {
    skillsInput.value = detected.slice(0, 8).join(", ");
  }
};

resumeTextInput?.addEventListener("input", hydrateSkillsFromResume);

resumeFileInput?.addEventListener("change", (event) => {
  const [file] = event.target.files;
  if (!file) return;
  if (file.size > 1.5 * 1024 * 1024) {
    setResumeStatus("Please upload a file smaller than 1.5MB.", true);
    event.target.value = "";
    return;
  }
  const reader = new FileReader();
  reader.onload = (loadEvent) => {
    resumeTextInput.value = loadEvent.target.result;
    setResumeStatus(
      `Loaded ${file.name} (${Math.round(file.size / 1024)} KB)`,
      false
    );
    hydrateSkillsFromResume();
  };
  reader.onerror = () => {
    setResumeStatus("Unable to read file.", true);
  };
  reader.readAsText(file);
});

(async () => {
  try {
    const response = await fetch(`${API_BASE}/jobs`);
    const data = await response.json();
    window.__cachedJobs = data.jobs || [];
    renderJobs(window.__cachedJobs.slice(0, 3));
    buildPulse(window.__cachedJobs);
    renderRecommendations([]);
    hydrateSkillsFromResume();
  } catch (error) {
    console.error("Initial load failed", error);
  }
})();

