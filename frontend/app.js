/* ============================================================
   ResumeAI — Frontend JavaScript
   Communicates with the FastAPI backend at /api/*
   ============================================================ */

const API = '';  // Same origin: Vercel routes /api/* to FastAPI

/* ── State ── */
let currentResult = null;

/* ============================================================
   TAB SWITCHING
   ============================================================ */
function switchTab(tab) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => {
    b.classList.remove('active');
    b.setAttribute('aria-selected', 'false');
  });

  document.getElementById(`panel-${tab}`).classList.add('active');
  const btn = document.getElementById(`tab-${tab}-btn`);
  btn.classList.add('active');
  btn.setAttribute('aria-selected', 'true');

  if (tab === 'history') loadHistory();
}

/* ============================================================
   FILE UPLOAD
   ============================================================ */
function onFileSelect(input, nameId, cardId) {
  const card = document.getElementById(cardId);
  const nameEl = document.getElementById(nameId);
  if (input.files.length > 0) {
    nameEl.textContent = '✅ ' + input.files[0].name;
    card.classList.add('has-file');
  } else {
    nameEl.textContent = '';
    card.classList.remove('has-file');
  }
  checkReady();
}

function onDragOver(e, cardId) {
  e.preventDefault();
  document.getElementById(cardId).classList.add('drag-over');
}

function onDragLeave(cardId) {
  document.getElementById(cardId).classList.remove('drag-over');
}

function onDrop(e, inputId, cardId) {
  e.preventDefault();
  const card = document.getElementById(cardId);
  card.classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (!file) return;
  const input = document.getElementById(inputId);
  const dt = new DataTransfer();
  dt.items.add(file);
  input.files = dt.files;
  input.dispatchEvent(new Event('change'));
}

function checkReady() {
  const hasResume = document.getElementById('resume-input').files.length > 0;
  const hasJd = document.getElementById('jd-input').files.length > 0;
  document.getElementById('analyze-btn').disabled = !(hasResume && hasJd);
}

/* ============================================================
   ANALYZE
   ============================================================ */
async function runAnalysis() {
  const resumeInput = document.getElementById('resume-input');
  const jdInput = document.getElementById('jd-input');

  if (!resumeInput.files.length || !jdInput.files.length) return;

  // UI: loading state
  setAnalyzeLoading(true);
  hideError();
  hideResults();

  const form = new FormData();
  form.append('resume', resumeInput.files[0]);
  form.append('job_description', jdInput.files[0]);

  try {
    const res = await fetch(`${API}/api/analyze`, { method: 'POST', body: form });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || 'Analysis failed.');
    }
    const data = await res.json();
    currentResult = data;
    renderResults(data);
  } catch (err) {
    showError(err.message || 'Could not reach the backend. Please check your setup.');
  } finally {
    setAnalyzeLoading(false);
  }
}

function setAnalyzeLoading(loading) {
  const btn = document.getElementById('analyze-btn');
  const text = btn.querySelector('.btn-text');
  const spinner = document.getElementById('btn-spinner');
  btn.disabled = loading;
  text.textContent = loading ? 'Analyzing…' : 'Analyze Resume';
  spinner.classList.toggle('hidden', !loading);
}

/* ============================================================
   RENDER RESULTS
   ============================================================ */
function renderResults(data) {
  const section = document.getElementById('results-section');
  section.classList.remove('hidden');

  // ── Score ring ──
  const score = Math.round(data.ats_score);
  animateScore(score);

  // ── Stat counts ──
  document.getElementById('matched-count').textContent = data.matched_skills.length;
  document.getElementById('missing-count').textContent = data.missing_skills.length;

  // ── Skill tags ──
  renderTags('matched-skills', data.matched_skills, false);
  renderTags('missing-skills', data.missing_skills, true);

  // ── AI feedback ──
  document.getElementById('ai-feedback').textContent = data.ai_feedback || '—';

  // ── Rewritten resume ──
  document.getElementById('rewritten-resume').value = data.rewritten_resume || '';

  // Scroll to results
  section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function animateScore(score) {
  const numEl = document.getElementById('ats-score-num');
  const ring = document.getElementById('ring-fill');
  const badge = document.getElementById('score-badge');

  // Circumference = 2π × 50 ≈ 314
  const circumference = 314;
  const offset = circumference - (score / 100) * circumference;

  // Inline SVG gradient (defined once)
  const svg = ring.closest('svg');
  if (!svg.querySelector('defs')) {
    svg.insertAdjacentHTML('afterbegin', `
      <defs>
        <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" style="stop-color:#6366f1"/>
          <stop offset="100%" style="stop-color:#a78bfa"/>
        </linearGradient>
      </defs>
    `);
  }

  // Animate ring
  ring.style.strokeDashoffset = offset;

  // Animate number counter
  let current = 0;
  const step = score / 60;
  const interval = setInterval(() => {
    current = Math.min(current + step, score);
    numEl.textContent = Math.round(current);
    if (current >= score) clearInterval(interval);
  }, 16);

  // Badge
  badge.className = 'score-badge';
  if (score >= 80) {
    badge.textContent = 'Excellent';
    badge.classList.add('badge-excellent');
  } else if (score >= 60) {
    badge.textContent = 'Good';
    badge.classList.add('badge-good');
  } else if (score >= 40) {
    badge.textContent = 'Fair';
    badge.classList.add('badge-fair');
  } else {
    badge.textContent = 'Needs Work';
    badge.classList.add('badge-poor');
  }
}

function renderTags(containerId, skills, isMissing) {
  const container = document.getElementById(containerId);
  if (!skills || skills.length === 0) {
    container.innerHTML = `<span style="color:var(--clr-text-dim);font-size:0.875rem">${isMissing ? 'None — great coverage! 🎉' : 'None found'}</span>`;
    return;
  }
  container.innerHTML = skills.map((s, i) =>
    `<span class="skill-tag" style="animation-delay:${i * 30}ms">${s}</span>`
  ).join('');
}

/* ============================================================
   DOWNLOAD PDF REPORT
   ============================================================ */
async function downloadReport() {
  if (!currentResult) return;
  const btn = document.getElementById('download-btn');
  btn.textContent = '⏳ Preparing…';
  btn.disabled = true;

  try {
    const res = await fetch(`${API}/api/report/${currentResult.id}`);
    if (!res.ok) throw new Error('Failed to fetch report.');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `resumeai_report_${currentResult.id}.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  } catch (err) {
    alert('Could not download report: ' + err.message);
  } finally {
    btn.textContent = '⬇️ Download Full PDF Report';
    btn.disabled = false;
  }
}

/* ============================================================
   HISTORY
   ============================================================ */
async function loadHistory() {
  const list = document.getElementById('history-list');
  list.innerHTML = `
    <div class="loading-indicator" id="history-loading">
      <div class="spinner-lg"></div>
      <p>Loading history…</p>
    </div>`;

  try {
    const res = await fetch(`${API}/api/history`);
    if (!res.ok) throw new Error(res.statusText);
    const items = await res.json();

    if (!items.length) {
      list.innerHTML = `
        <div class="empty-state">
          <div class="empty-state-icon">📂</div>
          <p>No analyses yet — run one from the Analyze tab.</p>
        </div>`;
      return;
    }

    list.innerHTML = items.map(item => {
      const date = new Date(item.created_at).toLocaleString();
      return `
        <div class="history-item">
          <div class="hist-info">
            <div class="hist-title">${escapeHtml(item.resume_filename || 'Unknown resume')}</div>
            <div class="hist-meta">JD: ${escapeHtml(item.job_title || '—')} · ${date}</div>
          </div>
          <div class="hist-score">${Math.round(item.ats_score)}<span style="font-size:0.8rem;color:var(--clr-text-dim)">/100</span></div>
          <button class="hist-dl-btn" onclick="downloadHistoryReport(${item.id})" id="hist-dl-${item.id}">
            ⬇️ PDF
          </button>
        </div>`;
    }).join('');
  } catch (err) {
    list.innerHTML = `
      <div class="empty-state">
        <div class="empty-state-icon">⚠️</div>
        <p>Could not load history: ${escapeHtml(err.message)}</p>
      </div>`;
  }
}

async function downloadHistoryReport(id) {
  const btn = document.getElementById(`hist-dl-${id}`);
  btn.textContent = '⏳';
  btn.disabled = true;

  try {
    const res = await fetch(`${API}/api/report/${id}`);
    if (!res.ok) throw new Error('Failed to fetch report.');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `resumeai_report_${id}.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  } catch (err) {
    alert('Could not download report: ' + err.message);
  } finally {
    btn.textContent = '⬇️ PDF';
    btn.disabled = false;
  }
}

/* ============================================================
   HELPERS
   ============================================================ */
function showError(msg) {
  const banner = document.getElementById('error-banner');
  document.getElementById('error-msg').textContent = msg;
  banner.classList.remove('hidden');
}

function hideError() {
  document.getElementById('error-banner').classList.add('hidden');
}

function hideResults() {
  document.getElementById('results-section').classList.add('hidden');
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}
