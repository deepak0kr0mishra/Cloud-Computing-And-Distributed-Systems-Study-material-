(function () {
  'use strict';

  const DATA = window.STUDY_DATA;
  if (!DATA) {
    document.getElementById('app').innerHTML =
      '<div class="empty-state"><h3>Study data not found</h3><p>Run <code>python3 site/build_site.py</code> to generate <code>data.js</code>.</p></div>';
    return;
  }

  const STORAGE_KEY = 'ccds_study_state_v1';
  const DEFAULT_STATE = {
    checks: {},        // { week01: { notes: bool, cheatsheet: bool, quiz: bool, lab: bool } }
    quizAnswers: {},   // { "week01-q01": "C" }
    bookmarks: {},     // { "week01-q01": true }
    lastRoute: '#/',
    mockSession: null, // { startedAt, remainingSec, answers: {}, flagged: {}, submitted: false, currentIdx: 0 }
    mockHistory: [],   // [{ date, score, total, correct }]
    readerScale: 1,
  };

  let state = loadState();
  let mockInterval = null;
  let pomoInterval = null;
  let pomoMode = 'focus';
  let pomoRemaining = 25 * 60;
  let pomoRunning = false;
  let toastTimer = null;

  // ---------- Storage ----------
  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return structuredClone(DEFAULT_STATE);
      return Object.assign(structuredClone(DEFAULT_STATE), JSON.parse(raw));
    } catch (e) {
      return structuredClone(DEFAULT_STATE);
    }
  }

  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) {}
  }

  function getWeekCheck(weekId) {
    if (!state.checks[weekId]) {
      state.checks[weekId] = { notes: false, cheatsheet: false, quiz: false, lab: false };
    }
    return state.checks[weekId];
  }

  // ---------- Helpers ----------
  function esc(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function showToast(msg) {
    const el = document.getElementById('toast');
    el.textContent = msg;
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.hidden = true; }, 2200);
  }

  function formatTime(sec) {
    const s = Math.max(0, Math.floor(sec));
    const m = Math.floor(s / 60);
    const r = s % 60;
    return `${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}`;
  }

  function applyReaderScale() {
    document.documentElement.style.setProperty('--reader-scale', String(state.readerScale || 1));
  }

  function renderMath(container) {
    if (!container || typeof window.renderMathInElement !== 'function') return;
    try {
      window.renderMathInElement(container, {
        delimiters: [
          { left: '$$', right: '$$', display: true },
          { left: '$', right: '$', display: false },
          { left: '\\(', right: '\\)', display: false },
          { left: '\\[', right: '\\]', display: true },
        ],
        throwOnError: false,
      });
    } catch (e) {}
  }

  function allQuestions() {
    const out = [];
    for (const w of DATA.weeks) {
      for (const q of w.questions) out.push({ ...q, weekShort: w.short, weekNum: w.num });
    }
    for (const q of DATA.mock.questions) {
      out.push({ ...q, weekShort: 'Mock Exam', weekNum: 'Mock' });
    }
    return out;
  }

  function computeStats() {
    let totalChecks = DATA.weeks.length * 4;
    let doneChecks = 0;
    let pyqAnswered = 0;
    let pyqCorrect = 0;
    let pyqTotal = 0;

    for (const w of DATA.weeks) {
      const c = getWeekCheck(w.id);
      if (c.notes) doneChecks++;
      if (c.cheatsheet) doneChecks++;
      if (c.quiz) doneChecks++;
      if (c.lab) doneChecks++;
      for (const q of w.questions) {
        pyqTotal++;
        const ans = state.quizAnswers[q.id];
        if (ans) {
          pyqAnswered++;
          if (ans === q.answer) pyqCorrect++;
        }
      }
    }

    const bookmarkedCount = Object.values(state.bookmarks).filter(Boolean).length;
    const missedCount = DATA.weeks.reduce((acc, w) =>
      acc + w.questions.filter(q => state.quizAnswers[q.id] && state.quizAnswers[q.id] !== q.answer).length, 0);

    return {
      pct: Math.round((doneChecks / totalChecks) * 100),
      doneChecks,
      totalChecks,
      pyqAnswered,
      pyqCorrect,
      pyqTotal,
      pyqAcc: pyqAnswered ? Math.round((pyqCorrect / pyqAnswered) * 100) : 0,
      bookmarkedCount,
      missedCount,
      bestMock: state.mockHistory.length ? Math.max(...state.mockHistory.map(h => h.score)) : null,
    };
  }

  // ---------- Sidebar ----------
  function renderSidebar(currentRoute) {
    const stats = computeStats();
    document.getElementById('sidebarProgressPct').textContent = `${stats.pct}%`;
    document.getElementById('sidebarProgressBar').style.width = `${stats.pct}%`;

    const isActive = (r) => currentRoute === r || (r !== '#/' && currentRoute.startsWith(r));
    const reviewCount = stats.bookmarkedCount + stats.missedCount;

    let html = `
      <div class="nav-section-label">Study</div>
      <a href="#/" class="nav-item ${currentRoute === '#/' ? 'active' : ''}">
        <span>Dashboard</span>
      </a>
      <a href="#/ref/start_here" class="nav-item ${isActive('#/ref/start_here') ? 'active' : ''}">
        <span>Study Roadmap</span>
      </a>
      <a href="#/mock" class="nav-item ${isActive('#/mock') ? 'active' : ''}">
        <span>Mock Exam (50Q)</span>
        <span class="nav-badge">90m</span>
      </a>
      <a href="#/review" class="nav-item ${isActive('#/review') ? 'active' : ''}">
        <span>Weak Spots</span>
        ${reviewCount ? `<span class="nav-badge">${reviewCount}</span>` : ''}
      </a>

      <div class="nav-section-label">Reference</div>
      <a href="#/ref/formulas" class="nav-item ${isActive('#/ref/formulas') ? 'active' : ''}">
        <span>Formula Sheet</span>
      </a>
      <a href="#/ref/complexity" class="nav-item ${isActive('#/ref/complexity') ? 'active' : ''}">
        <span>Complexity Matrix</span>
      </a>

      <div class="nav-section-label">8 Weeks</div>
    `;

    for (const w of DATA.weeks) {
      const c = getWeekCheck(w.id);
      const count = [c.notes, c.cheatsheet, c.quiz, c.lab].filter(Boolean).length;
      const done = count === 4;
      const active = currentRoute.startsWith(`#/week/${w.id}`);
      html += `
        <a href="#/week/${w.id}/notes" class="nav-item ${active ? 'active' : ''} ${done ? 'done' : ''}">
          <span class="nav-week-num">${w.num}</span>
          <span>${esc(w.short)}</span>
          <span class="nav-badge">${count}/4</span>
        </a>
      `;
    }

    document.getElementById('sidebarNav').innerHTML = html;
  }

  function setBreadcrumb(text) {
    document.getElementById('breadcrumb').textContent = text;
  }

  function closeMobileSidebar() {
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('sidebarBackdrop').classList.remove('open');
  }

  // ---------- Bespoke Vector Graphics ----------
  const WEEK_GLYPHS = {
    week01: `<svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4 24 9 14 14 4 9 14 4Z" fill="currentColor" fill-opacity="0.14"/><path d="M4 14 14 19 24 14"/><path d="M4 19 14 24 24 19"/></svg>`,
    week02: `<svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="7" height="6" rx="1.5" fill="currentColor" fill-opacity="0.14"/><rect x="18" y="4" width="7" height="6" rx="1.5"/><rect x="10.5" y="18" width="7" height="6" rx="1.5" fill="currentColor" fill-opacity="0.14"/><path d="M6.5 10v3a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2v-3"/><path d="M14 15v3"/></svg>`,
    week03: `<svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="14" cy="14" r="9" stroke-dasharray="3 3"/><circle cx="14" cy="5" r="3" fill="currentColor"/><circle cx="22" cy="18" r="2.5" fill="var(--surface)"/><circle cx="6" cy="18" r="2.5" fill="var(--surface)"/></svg>`,
    week04: `<svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h20M4 14h20M4 20h20" opacity="0.45"/><circle cx="8" cy="8" r="2" fill="currentColor"/><circle cx="15" cy="14" r="2" fill="currentColor"/><circle cx="21" cy="20" r="2" fill="currentColor"/><path d="M9.5 9.2 13.5 12.8M16.5 15.2 19.5 18.8"/></svg>`,
    week05: `<svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4 24 21H4L14 4Z" fill="currentColor" fill-opacity="0.12"/><circle cx="14" cy="14" r="2.2" fill="currentColor"/><circle cx="14" cy="4.5" r="1.5" fill="currentColor"/><circle cx="4.5" cy="21" r="1.5" fill="currentColor"/><circle cx="23.5" cy="21" r="1.5" fill="currentColor"/></svg>`,
    week06: `<svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="14" cy="7" rx="8.5" ry="3.2" fill="currentColor" fill-opacity="0.14"/><path d="M5.5 7v7c0 1.8 3.8 3.2 8.5 3.2s8.5-1.4 8.5-3.2V7"/><path d="M5.5 14v7c0 1.8 3.8 3.2 8.5 3.2s8.5-1.4 8.5-3.2v-7"/></svg>`,
    week07: `<svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="14" cy="14" r="9.5"/><path d="M14 4.5C19 9 19 19 14 23.5" opacity="0.55"/><path d="M5.2 10.5Q14 14 22.8 10.5"/><circle cx="14" cy="4.5" r="2" fill="currentColor"/><circle cx="22.8" cy="10.5" r="2" fill="var(--surface)"/><circle cx="5.2" cy="10.5" r="2" fill="var(--surface)"/><circle cx="14" cy="23.5" r="2" fill="currentColor"/></svg>`,
    week08: `<svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="6" height="5" rx="1.2" fill="currentColor" fill-opacity="0.14"/><rect x="3" y="18" width="6" height="5" rx="1.2" fill="currentColor" fill-opacity="0.14"/><rect x="19" y="11.5" width="6" height="5" rx="1.2" fill="currentColor"/><path d="M9 7.5h3.5a2 2 0 0 1 2 2v3a2 2 0 0 0 2 2H19"/><path d="M9 20.5h3.5a2 2 0 0 0 2-2v-3"/></svg>`,
  };

  const HERO_CONSTELLATION_SVG = `
    <svg class="hero-svg" viewBox="0 0 360 250" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <defs>
        <linearGradient id="edgeGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#7b93ff" stop-opacity="0.9"/>
          <stop offset="100%" stop-color="#2dd4bf" stop-opacity="0.4"/>
        </linearGradient>
        <radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#4f6dff" stop-opacity="0.45"/>
          <stop offset="100%" stop-color="#4f6dff" stop-opacity="0"/>
        </radialGradient>
      </defs>

      <!-- Soft glow -->
      <circle cx="180" cy="125" r="95" fill="url(#coreGlow)"/>

      <!-- Orbit rings (DHT / Consensus) -->
      <circle cx="180" cy="125" r="88" stroke="rgba(255,255,255,0.12)" stroke-dasharray="4 6"/>
      <ellipse cx="180" cy="125" rx="126" ry="52" stroke="rgba(123,147,255,0.28)" transform="rotate(-14 180 125)"/>
      <ellipse cx="180" cy="125" rx="126" ry="52" stroke="rgba(45,212,191,0.22)" transform="rotate(22 180 125)"/>

      <!-- Connecting mesh edges -->
      <path d="M92 78 L180 125 L268 74 M92 174 L180 125 L266 176 M180 37 L180 125 L180 213" stroke="url(#edgeGrad)" stroke-width="1.4" stroke-opacity="0.75"/>
      <path d="M92 78 L180 37 L268 74 L266 176 L180 213 L92 174 Z" stroke="rgba(255,255,255,0.18)" stroke-width="1.2"/>

      <!-- Outer distributed nodes -->
      <g>
        <circle cx="180" cy="37" r="14" fill="#171e36" stroke="#7b93ff" stroke-width="1.5"/>
        <circle cx="180" cy="37" r="4.5" fill="#7b93ff"/>
        <circle cx="268" cy="74" r="12" fill="#171e36" stroke="#2dd4bf" stroke-width="1.5"/>
        <circle cx="268" cy="74" r="4" fill="#2dd4bf"/>
        <circle cx="266" cy="176" r="12" fill="#171e36" stroke="#7b93ff" stroke-width="1.5"/>
        <circle cx="266" cy="176" r="3.8" fill="#c2ceff"/>
        <circle cx="180" cy="213" r="13" fill="#171e36" stroke="#2dd4bf" stroke-width="1.5"/>
        <circle cx="180" cy="213" r="4" fill="#2dd4bf"/>
        <circle cx="92" cy="174" r="12" fill="#171e36" stroke="#7b93ff" stroke-width="1.5"/>
        <circle cx="92" cy="174" r="3.8" fill="#c2ceff"/>
        <circle cx="92" cy="78" r="12" fill="#171e36" stroke="#fbbf24" stroke-width="1.5"/>
        <circle cx="92" cy="78" r="4" fill="#fbbf24"/>
      </g>

      <!-- Subtle pulse halos -->
      <circle class="svg-pulse" cx="180" cy="125" r="34" stroke="#7b93ff" stroke-width="1.2" stroke-opacity="0.6"/>
      <circle class="svg-pulse svg-pulse-delay" cx="180" cy="125" r="48" stroke="#2dd4bf" stroke-width="1" stroke-opacity="0.35"/>

      <!-- Center Leader / Quorum Core -->
      <rect x="150" y="95" width="60" height="60" rx="16" fill="#2b4eff" stroke="#99abff" stroke-width="1.6"/>
      <path d="M180 109 L197 117.5 L180 126 L163 117.5 Z" fill="#fff" fill-opacity="0.95"/>
      <path d="M163 125.5 L180 134 L197 125.5" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity="0.88"/>
      <path d="M163 132.5 L180 141 L197 132.5" stroke="#a5f3fc" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>

      <!-- Tiny mono coordinate labels -->
      <text x="180" y="18" text-anchor="middle" fill="#9fb0d8" font-family="JetBrains Mono, monospace" font-size="9" letter-spacing="0.08em">CONSENSUS · PAXOS</text>
      <text x="180" y="242" text-anchor="middle" fill="#9fb0d8" font-family="JetBrains Mono, monospace" font-size="9" letter-spacing="0.08em">CHORD DHT · N = 2ᵐ</text>
    </svg>
  `;

  function radialGaugeSvg(pct) {
    const r = 20;
    const c = 2 * Math.PI * r;
    const offset = c - (pct / 100) * c;
    return `
      <svg class="radial-gauge" viewBox="0 0 52 52" aria-hidden="true">
        <circle cx="26" cy="26" r="${r}" fill="none" stroke="var(--surface-2)" stroke-width="5"/>
        <circle cx="26" cy="26" r="${r}" fill="none" stroke="var(--accent)" stroke-width="5"
          stroke-linecap="round" stroke-dasharray="${c.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"
          transform="rotate(-90 26 26)"/>
      </svg>
    `;
  }

  // ---------- Views ----------
  function renderDashboard() {
    const stats = computeStats();
    setBreadcrumb('Dashboard');

    const continueHref = state.lastRoute && state.lastRoute !== '#/' ? state.lastRoute : '#/week/week01/notes';
    const continueLabel = state.lastRoute && state.lastRoute !== '#/' ? 'Continue studying →' : 'Start Week 01 →';

    let weekCards = '';
    for (const w of DATA.weeks) {
      const c = getWeekCheck(w.id);
      const doneCnt = [c.notes, c.cheatsheet, c.quiz, c.lab].filter(Boolean).length;
      const pct = Math.round((doneCnt / 4) * 100);
      const answered = w.questions.filter(q => state.quizAnswers[q.id]).length;
      const correct = w.questions.filter(q => state.quizAnswers[q.id] === q.answer).length;
      const quizBadge = answered ? `${correct}/${answered}` : `${w.questions.length}Q`;
      const glyph = WEEK_GLYPHS[w.id] || WEEK_GLYPHS.week01;

      weekCards += `
        <div class="week-card">
          <div class="week-card-head">
            <div class="week-glyph" aria-hidden="true">${glyph}</div>
            <div class="week-card-title-wrap">
              <div class="week-meta-row">
                <span class="week-num-label">WEEK ${w.num}</span>
                <span class="tag ${correct === w.questions.length && answered ? 'tag-success' : ''}">${quizBadge}</span>
              </div>
              <h3>${esc(w.title)}</h3>
            </div>
          </div>
          <div class="week-card-bar"><span style="width:${pct}%"></span></div>
          <div class="week-links">
            <a class="week-link" href="#/week/${w.id}/notes">Notes · ${w.notes.readMins}m</a>
            <a class="week-link" href="#/week/${w.id}/cheatsheet">Cheatsheet</a>
            <a class="week-link" href="#/week/${w.id}/quiz">PYQ Drill</a>
            <a class="week-link" href="#/week/${w.id}/lab">Lab</a>
          </div>
          <div class="week-checks" data-week="${w.id}">
            <label class="check-toggle"><input type="checkbox" data-check="notes" ${c.notes ? 'checked' : ''}/> Notes</label>
            <label class="check-toggle"><input type="checkbox" data-check="cheatsheet" ${c.cheatsheet ? 'checked' : ''}/> Cheatsheet</label>
            <label class="check-toggle"><input type="checkbox" data-check="quiz" ${c.quiz ? 'checked' : ''}/> PYQs</label>
            <label class="check-toggle"><input type="checkbox" data-check="lab" ${c.lab ? 'checked' : ''}/> Lab</label>
          </div>
        </div>
      `;
    }

    const app = document.getElementById('app');
    app.innerHTML = `
      <section class="hero-banner">
        <div class="hero-copy">
          <div class="hero-pill"><span class="live-dot"></span> ${esc(DATA.meta.courseCode)} · ${esc(DATA.meta.institution)}</div>
          <h1>${esc(DATA.meta.courseTitle)}</h1>
          <p>A crisp, distraction-free studio with all 8 weeks of deep notes, rapid cheatsheets, ${DATA.meta.totalPyqs} interactive PYQs, and a timed ${DATA.meta.totalMock}-question mock exam.</p>
          <div class="hero-actions">
            <a href="${continueHref}" class="btn btn-hero-light">${continueLabel}</a>
            <a href="#/mock" class="btn btn-hero-ghost">50Q Mock Exam</a>
            <a href="#/ref/formulas" class="btn btn-hero-ghost">Formula Sheet</a>
          </div>
        </div>
        <div class="hero-visual">
          ${HERO_CONSTELLATION_SVG}
        </div>
      </section>

      <section class="stats-grid">
        <div class="stat-card">
          <div>
            <div class="stat-label">Course Mastery</div>
            <div class="stat-value" id="dashMasteryVal">${stats.pct}%</div>
            <div class="stat-sub" id="dashMasterySub">${stats.doneChecks} of ${stats.totalChecks} milestones</div>
          </div>
          <div id="dashMasteryGauge">${radialGaugeSvg(stats.pct)}</div>
        </div>
        <div class="stat-card">
          <div>
            <div class="stat-label">PYQ Accuracy</div>
            <div class="stat-value">${stats.pyqAnswered ? stats.pyqAcc + '%' : '—'}</div>
            <div class="stat-sub">${stats.pyqCorrect}/${stats.pyqAnswered} right (${stats.pyqTotal} total)</div>
          </div>
        </div>
        <div class="stat-card">
          <div>
            <div class="stat-label">Best Mock Score</div>
            <div class="stat-value">${stats.bestMock !== null ? stats.bestMock + '/100' : '—'}</div>
            <div class="stat-sub">${state.mockHistory.length} attempt${state.mockHistory.length === 1 ? '' : 's'}</div>
          </div>
        </div>
        <div class="stat-card">
          <div>
            <div class="stat-label">Weak Spots</div>
            <div class="stat-value">${stats.missedCount + stats.bookmarkedCount}</div>
            <div class="stat-sub">${stats.missedCount} missed · ${stats.bookmarkedCount} starred</div>
          </div>
        </div>
      </section>

      <div class="section-header">
        <h2>8-Week Modules</h2>
        <span class="muted small">Track every milestone as you study</span>
      </div>
      <section class="week-grid">${weekCards}</section>

      <div class="section-header">
        <h2>Quick Exam References</h2>
      </div>
      <section class="quick-refs">
        <a href="#/ref/start_here" class="ref-card">
          <div class="ref-icon">
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg>
          </div>
          <strong>Start Here Roadmap</strong>
          <span>Plain-English step-by-step study order for all 8 weeks.</span>
        </a>
        <a href="#/ref/formulas" class="ref-card">
          <div class="ref-icon">
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 4H6l7 8-7 8h12"/></svg>
          </div>
          <strong>Master Formula Sheet</strong>
          <span>Quorum math, Sandpiper, Cristian, Chord, and availability formulas.</span>
        </a>
        <a href="#/ref/complexity" class="ref-card">
          <div class="ref-icon">
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18"/></svg>
          </div>
          <strong>Master Complexity Matrix</strong>
          <span>Exact message, time, space, and fault bounds side by side.</span>
        </a>
      </section>
    `;

    app.querySelectorAll('.week-checks input[type="checkbox"]').forEach(cb => {
      cb.addEventListener('change', (e) => {
        const card = e.target.closest('.week-card');
        const wid = e.target.closest('.week-checks').dataset.week;
        const key = e.target.dataset.check;
        const checks = getWeekCheck(wid);
        checks[key] = e.target.checked;
        saveState();
        renderSidebar('#/');
        const doneCnt = [checks.notes, checks.cheatsheet, checks.quiz, checks.lab].filter(Boolean).length;
        const barSpan = card.querySelector('.week-card-bar > span');
        if (barSpan) barSpan.style.width = `${Math.round((doneCnt / 4) * 100)}%`;
        const s = computeStats();
        document.getElementById('dashMasteryVal').textContent = `${s.pct}%`;
        document.getElementById('dashMasterySub').textContent = `${s.doneChecks} of ${s.totalChecks} milestones`;
        document.getElementById('dashMasteryGauge').innerHTML = radialGaugeSvg(s.pct);
      });
    });
  }

  function renderReference(refId) {
    const doc = DATA.refs[refId];
    if (!doc) return renderDashboard();
    setBreadcrumb(doc.short);

    const tocHtml = doc.toc.length ? `
      <aside class="toc-panel" aria-label="On this page">
        <div class="toc-title">On this page</div>
        <ul class="toc-list">
          ${doc.toc.map(t => `<li class="level-${t.level}"><a href="#${t.id}" data-scroll="${t.id}">${esc(t.text)}</a></li>`).join('')}
        </ul>
      </aside>
    ` : '';

    const app = document.getElementById('app');
    app.innerHTML = `
      <div class="reader-layout ${doc.toc.length ? '' : 'no-toc'}">
        <article class="prose-card">
          <div class="prose">${doc.html}</div>
          <div class="reader-footer-nav">
            <a href="#/" class="btn btn-secondary">← Back to Dashboard</a>
            <button class="btn btn-secondary" onclick="window.print()">Print / Save PDF</button>
          </div>
        </article>
        ${tocHtml}
      </div>
    `;
    bindTocLinks(app);
    renderMath(app);
  }

  function bindTocLinks(root) {
    root.querySelectorAll('[data-scroll]').forEach(a => {
      a.addEventListener('click', (e) => {
        e.preventDefault();
        const target = document.getElementById(a.dataset.scroll);
        if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });
  }

  function renderWeek(weekId, tab, queryParams) {
    const idx = DATA.weeks.findIndex(w => w.id === weekId);
    if (idx === -1) return renderDashboard();
    const w = DATA.weeks[idx];
    const prev = idx > 0 ? DATA.weeks[idx - 1] : null;
    const next = idx < DATA.weeks.length - 1 ? DATA.weeks[idx + 1] : null;
    const checks = getWeekCheck(w.id);

    const tabName = { notes: 'Notes', cheatsheet: 'Cheatsheet', quiz: 'PYQ Drill', lab: 'Lab' }[tab] || 'Notes';
    setBreadcrumb(`Week ${w.num} · ${tabName}`);

    const checkKey = tab === 'notes' || tab === 'cheatsheet' || tab === 'quiz' || tab === 'lab' ? tab : 'notes';
    const isDone = !!checks[checkKey];

    const headerHtml = `
      <div class="week-header">
        <div>
          <div class="week-num-label">WEEK ${w.num} OF ${DATA.weeks.length}</div>
          <h1>${esc(w.title)}</h1>
        </div>
        <button class="btn ${isDone ? 'btn-success' : 'btn-secondary'}" id="markDoneBtn">
          ${isDone ? '✓ Completed' : `Mark ${tabName} done`}
        </button>
      </div>
      <div class="tab-bar">
        <a href="#/week/${w.id}/notes" class="tab-link ${tab === 'notes' ? 'active' : ''}">Notes (${w.notes.readMins}m)</a>
        <a href="#/week/${w.id}/cheatsheet" class="tab-link ${tab === 'cheatsheet' ? 'active' : ''}">Cheatsheet (${w.cheatsheet.readMins}m)</a>
        <a href="#/week/${w.id}/quiz" class="tab-link ${tab === 'quiz' ? 'active' : ''}">PYQ Drill (${w.questions.length}Q)</a>
        <a href="#/week/${w.id}/lab" class="tab-link ${tab === 'lab' ? 'active' : ''}">Lab Guide</a>
      </div>
    `;

    const app = document.getElementById('app');

    if (tab === 'quiz') {
      app.innerHTML = headerHtml + `<div id="quizHost"></div>`;
      renderQuizInto(document.getElementById('quizHost'), w.questions, {
        storageMode: 'instant',
        weekId: w.id,
        focusQ: queryParams.get('q') ? parseInt(queryParams.get('q'), 10) : null,
      });
    } else {
      const doc = tab === 'cheatsheet' ? w.cheatsheet : tab === 'lab' ? w.labDoc : w.notes;
      const bodyHtml = doc && doc.html
        ? doc.html
        : `<p class="muted">No content available for this tab yet.</p>`;
      const toc = (doc && doc.toc) || [];
      const tocHtml = toc.length ? `
        <aside class="toc-panel" aria-label="On this page">
          <div class="toc-title">On this page</div>
          <ul class="toc-list">
            ${toc.map(t => `<li class="level-${t.level}"><a href="#${t.id}" data-scroll="${t.id}">${esc(t.text)}</a></li>`).join('')}
          </ul>
        </aside>
      ` : '';

      const nextLink = tab === 'notes'
        ? `<a href="#/week/${w.id}/cheatsheet" class="btn btn-primary">Next: Cheatsheet →</a>`
        : tab === 'cheatsheet'
          ? `<a href="#/week/${w.id}/quiz" class="btn btn-primary">Next: PYQ Drill →</a>`
          : next
            ? `<a href="#/week/${next.id}/notes" class="btn btn-primary">Week ${next.num}: ${esc(next.short)} →</a>`
            : `<a href="#/mock" class="btn btn-primary">Take 50Q Mock Exam →</a>`;

      const prevLink = tab === 'notes' && prev
        ? `<a href="#/week/${prev.id}/notes" class="btn btn-secondary">← Week ${prev.num}</a>`
        : tab === 'cheatsheet'
          ? `<a href="#/week/${w.id}/notes" class="btn btn-secondary">← Notes</a>`
          : tab === 'lab'
            ? `<a href="#/week/${w.id}/quiz" class="btn btn-secondary">← PYQ Drill</a>`
            : `<a href="#/" class="btn btn-secondary">← Dashboard</a>`;

      app.innerHTML = headerHtml + `
        <div class="reader-layout ${toc.length ? '' : 'no-toc'}">
          <article class="prose-card">
            <div class="prose">${bodyHtml}</div>
            <div class="reader-footer-nav">
              ${prevLink}
              <div style="display:flex;gap:8px;flex-wrap:wrap">
                <button class="btn btn-secondary" onclick="window.print()">Print</button>
                ${nextLink}
              </div>
            </div>
          </article>
          ${tocHtml}
        </div>
      `;
      bindTocLinks(app);
      renderMath(app);
    }

    document.getElementById('markDoneBtn').addEventListener('click', () => {
      checks[checkKey] = !checks[checkKey];
      saveState();
      showToast(checks[checkKey] ? `Marked Week ${w.num} ${tabName} complete` : `Unmarked Week ${w.num} ${tabName}`);
      renderWeek(weekId, tab, queryParams);
      renderSidebar(location.hash || '#/');
    });
  }

  function renderQuizInto(host, questions, opts) {
    let filter = 'all'; // all | missed | starred

    function paint() {
      const answered = questions.filter(q => !!state.quizAnswers[q.id]);
      const correct = answered.filter(q => state.quizAnswers[q.id] === q.answer);
      const missed = answered.filter(q => state.quizAnswers[q.id] !== q.answer);
      const starred = questions.filter(q => state.bookmarks[q.id]);

      const visible = questions.filter(q => {
        if (filter === 'missed') return state.quizAnswers[q.id] && state.quizAnswers[q.id] !== q.answer;
        if (filter === 'starred') return !!state.bookmarks[q.id];
        return true;
      });

      const toolbar = `
        <div class="quiz-toolbar">
          <div class="quiz-stats">
            <span>Answered: <strong>${answered.length}/${questions.length}</strong></span>
            <span>Correct: <strong>${correct.length}</strong></span>
            ${answered.length ? `<span>Accuracy: <strong>${Math.round((correct.length / answered.length) * 100)}%</strong></span>` : ''}
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
            <button class="chip ${filter === 'all' ? 'active' : ''}" data-filter="all">All (${questions.length})</button>
            <button class="chip ${filter === 'missed' ? 'active' : ''}" data-filter="missed">Missed (${missed.length})</button>
            <button class="chip ${filter === 'starred' ? 'active' : ''}" data-filter="starred">Starred (${starred.length})</button>
            ${answered.length ? `<button class="btn btn-secondary btn-sm" id="resetQuizBtn">Reset</button>` : ''}
          </div>
        </div>
      `;

      const cards = visible.length ? visible.map(q => {
        const picked = state.quizAnswers[q.id];
        const isBookmarked = !!state.bookmarks[q.id];
        const isCorrect = picked && picked === q.answer;
        const weekBadge = opts.showWeek && q.weekNum ? `<span class="tag">W${esc(q.weekNum)}</span>` : '';

        return `
          <div class="q-card ${isBookmarked ? 'bookmarked' : ''}" id="card-${q.id}">
            <div class="q-header">
              <div class="q-meta">
                <span class="q-num">Q${q.num}</span>
                ${weekBadge}
                <span class="tag">${esc(q.tag)}</span>
              </div>
              <button class="star-btn ${isBookmarked ? 'active' : ''}" data-star="${q.id}" title="Star question">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="${isBookmarked ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
              </button>
            </div>
            <div class="q-prompt">${q.promptHtml}</div>
            <div class="options-list">
              ${q.options.map(o => {
                let cls = 'option-btn';
                if (picked) {
                  if (o.key === q.answer) cls += ' correct';
                  else if (o.key === picked) cls += ' wrong';
                }
                return `
                  <button class="${cls}" data-qid="${q.id}" data-opt="${o.key}" ${picked ? 'disabled' : ''}>
                    <span class="option-key">${o.key}</span>
                    <span>${o.html}</span>
                  </button>
                `;
              }).join('')}
            </div>
            ${picked ? `
              <div class="q-explanation ${isCorrect ? '' : 'is-wrong'}">
                <strong>${isCorrect ? 'Correct!' : `Answer: (${q.answer}).`}</strong> ${q.explanationHtml}
              </div>
            ` : ''}
          </div>
        `;
      }).join('') : `
        <div class="empty-state">
          <h3>Nothing here yet</h3>
          <p>${filter === 'missed' ? 'No missed questions in this set.' : 'Click the star icon on any tricky question to save it here.'}</p>
        </div>
      `;

      host.innerHTML = toolbar + cards;
      renderMath(host);

      host.querySelectorAll('[data-filter]').forEach(btn => {
        btn.addEventListener('click', () => { filter = btn.dataset.filter; paint(); });
      });

      host.querySelectorAll('[data-star]').forEach(btn => {
        btn.addEventListener('click', () => {
          const qid = btn.dataset.star;
          state.bookmarks[qid] = !state.bookmarks[qid];
          saveState();
          renderSidebar(location.hash || '#/');
          paint();
        });
      });

      host.querySelectorAll('[data-qid]').forEach(btn => {
        btn.addEventListener('click', () => {
          const qid = btn.dataset.qid;
          const opt = btn.dataset.opt;
          state.quizAnswers[qid] = opt;
          // Auto-mark quiz check complete if all questions in this week answered
          if (opts.weekId && questions.every(q => !!state.quizAnswers[q.id])) {
            getWeekCheck(opts.weekId).quiz = true;
          }
          saveState();
          renderSidebar(location.hash || '#/');
          paint();
          if (opts.onChange) opts.onChange();
        });
      });

      const resetBtn = host.querySelector('#resetQuizBtn');
      if (resetBtn) {
        resetBtn.addEventListener('click', () => {
          if (!confirm('Clear your answers for these questions?')) return;
          for (const q of questions) delete state.quizAnswers[q.id];
          saveState();
          renderSidebar(location.hash || '#/');
          paint();
          showToast('Quiz answers cleared');
        });
      }
    }

    paint();

    if (opts.focusQ) {
      const target = questions.find(q => q.num === opts.focusQ);
      if (target) {
        setTimeout(() => {
          const el = document.getElementById(`card-${target.id}`);
          if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }, 60);
      }
    }
  }

  // ---------- Weak Spots Review ----------
  function renderReview() {
    setBreadcrumb('Weak Spots');
    const items = allQuestions().filter(q =>
      state.bookmarks[q.id] || (state.quizAnswers[q.id] && state.quizAnswers[q.id] !== q.answer)
    );

    const app = document.getElementById('app');
    app.innerHTML = `
      <div class="week-header">
        <div>
          <div class="week-num-label">REVIEW</div>
          <h1>Weak Spots &amp; Starred Questions</h1>
        </div>
      </div>
      <p class="muted" style="margin-top:-6px;margin-bottom:18px">Every question you missed or starred across all 8 weeks and the mock exam appears here.</p>
      <div id="reviewHost"></div>
    `;

    if (!items.length) {
      document.getElementById('reviewHost').innerHTML = `
        <div class="empty-state">
          <h3>No weak spots yet</h3>
          <p>Attempt a weekly PYQ drill or star tricky questions to build a focused revision list.</p>
          <a href="#/week/week01/quiz" class="btn btn-primary" style="margin-top:12px">Start Week 01 PYQs</a>
        </div>
      `;
      return;
    }

    renderQuizInto(document.getElementById('reviewHost'), items, { showWeek: true });
  }

  // ---------- Mock Exam Simulator ----------
  function ensureMockSession() {
    if (!state.mockSession) {
      state.mockSession = {
        startedAt: Date.now(),
        remainingSec: DATA.mock.durationMins * 60,
        answers: {},
        flagged: {},
        submitted: false,
        paused: true,
        currentIdx: 0,
      };
      saveState();
    }
    return state.mockSession;
  }

  function stopMockTimer() {
    if (mockInterval) {
      clearInterval(mockInterval);
      mockInterval = null;
    }
  }

  function startMockTimer() {
    stopMockTimer();
    const session = ensureMockSession();
    if (session.submitted || session.paused) return;
    mockInterval = setInterval(() => {
      if (!state.mockSession || state.mockSession.submitted || state.mockSession.paused) {
        stopMockTimer();
        return;
      }
      state.mockSession.remainingSec = Math.max(0, state.mockSession.remainingSec - 1);
      const tEl = document.getElementById('mockTimerDisplay');
      if (tEl) {
        tEl.textContent = formatTime(state.mockSession.remainingSec);
        tEl.classList.toggle('warning', state.mockSession.remainingSec <= 300);
      }
      if (state.mockSession.remainingSec % 5 === 0) saveState();
      if (state.mockSession.remainingSec === 0) {
        submitMock();
      }
    }, 1000);
  }

  function submitMock() {
    stopMockTimer();
    const s = ensureMockSession();
    if (s.submitted) return;
    s.submitted = true;
    s.paused = true;

    let correct = 0;
    for (const q of DATA.mock.questions) {
      if (s.answers[q.id] === q.answer) correct++;
    }
    const score = correct * DATA.mock.marksPerQuestion;
    const total = DATA.mock.questions.length * DATA.mock.marksPerQuestion;
    state.mockHistory.unshift({
      date: new Date().toLocaleDateString(),
      score,
      total,
      correct,
    });
    state.mockHistory = state.mockHistory.slice(0, 10);
    saveState();
    renderMock();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function renderMock(queryParams) {
    setBreadcrumb('Mock Exam (50Q)');
    const s = ensureMockSession();
    const questions = DATA.mock.questions;
    const focusQ = queryParams && queryParams.get('q') ? parseInt(queryParams.get('q'), 10) : null;
    if (focusQ && focusQ >= 1 && focusQ <= questions.length) {
      s.currentIdx = focusQ - 1;
    }

    const app = document.getElementById('app');

    let summaryHtml = '';
    if (s.submitted) {
      let correct = 0;
      const byWeek = {};
      for (const w of DATA.weeks) byWeek[w.id] = { num: w.num, short: w.short, right: 0, total: 0 };
      for (const q of questions) {
        const right = s.answers[q.id] === q.answer;
        if (right) correct++;
        if (q.weekId && byWeek[q.weekId]) {
          byWeek[q.weekId].total++;
          if (right) byWeek[q.weekId].right++;
        }
      }
      const score = correct * DATA.mock.marksPerQuestion;
      summaryHtml = `
        <div class="score-banner">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:16px">
            <div>
              <div class="week-num-label">MOCK EXAM RESULT</div>
              <div class="score-big">${score} / 100</div>
              <div class="muted">${correct} of ${questions.length} correct · Time remaining: ${formatTime(s.remainingSec)}</div>
            </div>
            <button class="btn btn-primary" id="retakeMockBtn">Retake Exam</button>
          </div>
          <div class="breakdown-grid">
            ${Object.values(byWeek).map(b => `
              <div class="breakdown-item">
                <div class="muted">Week ${b.num}</div>
                <strong>${b.right}/${b.total}</strong>
                <div class="muted" style="font-size:11px">${esc(b.short)}</div>
              </div>
            `).join('')}
          </div>
        </div>
      `;
    }

    const answeredCount = questions.filter(q => !!s.answers[q.id]).length;
    const paletteHtml = questions.map((q, i) => {
      let cls = 'palette-cell';
      if (s.submitted) {
        cls += s.answers[q.id] === q.answer ? ' graded-right' : ' graded-wrong';
      } else if (s.flagged[q.id]) {
        cls += ' flagged';
      } else if (s.answers[q.id]) {
        cls += ' answered';
      }
      if (i === s.currentIdx && !s.submitted) cls += ' current';
      return `<button class="${cls}" data-jump="${i}">${q.num}</button>`;
    }).join('');

    const qCards = questions.map((q, i) => {
      const picked = s.answers[q.id];
      const flagged = !!s.flagged[q.id];
      const isRight = s.submitted && picked === q.answer;
      return `
        <div class="q-card ${flagged ? 'bookmarked' : ''}" id="mock-q-${i}">
          <div class="q-header">
            <div class="q-meta">
              <span class="q-num">Q${q.num}</span>
              ${q.weekId ? `<span class="tag">${esc(q.weekId.replace('week', 'W'))}</span>` : ''}
              <span class="tag">${esc(q.tag)}</span>
            </div>
            ${!s.submitted ? `
              <button class="chip ${flagged ? 'active' : ''}" data-flag="${q.id}">
                ${flagged ? 'Flagged' : 'Flag'}
              </button>
            ` : `<span class="tag ${isRight ? 'tag-success' : 'tag-amber'}">${isRight ? '+2' : '0'}</span>`}
          </div>
          <div class="q-prompt">${q.promptHtml}</div>
          <div class="options-list">
            ${q.options.map(o => {
              let cls = 'option-btn';
              if (s.submitted) {
                if (o.key === q.answer) cls += ' correct';
                else if (o.key === picked) cls += ' wrong';
              } else if (picked === o.key) {
                cls += ' selected';
              }
              return `
                <button class="${cls}" data-mock-qid="${q.id}" data-mock-opt="${o.key}" ${s.submitted ? 'disabled' : ''}>
                  <span class="option-key">${o.key}</span>
                  <span>${o.html}</span>
                </button>
              `;
            }).join('')}
          </div>
          ${s.submitted ? `
            <div class="q-explanation ${isRight ? '' : 'is-wrong'}">
              <strong>${isRight ? 'Correct!' : `Answer: (${q.answer}).`}</strong> ${q.explanationHtml}
            </div>
          ` : ''}
        </div>
      `;
    }).join('');

    app.innerHTML = `
      <div class="week-header">
        <div>
          <div class="week-num-label">TIMED EXAM SIMULATOR</div>
          <h1>${esc(DATA.mock.title)}</h1>
        </div>
      </div>
      ${summaryHtml}
      <div class="mock-layout">
        <div>${qCards}</div>
        <aside class="mock-sidebar">
          <div class="muted small" style="text-align:center">Time Remaining</div>
          <div class="mock-timer ${s.remainingSec <= 300 ? 'warning' : ''}" id="mockTimerDisplay">${formatTime(s.remainingSec)}</div>
          ${!s.submitted ? `
            <div style="display:flex;gap:6px;margin-bottom:10px">
              <button class="btn btn-secondary btn-sm" style="flex:1" id="toggleMockTimerBtn">${s.paused ? 'Start timer' : 'Pause'}</button>
              <button class="btn btn-secondary btn-sm" id="resetMockBtn">Reset</button>
            </div>
          ` : ''}
          <div class="progress-label" style="margin-top:8px">
            <span>Answered</span>
            <strong>${answeredCount}/${questions.length}</strong>
          </div>
          <div class="palette-grid">${paletteHtml}</div>
          ${!s.submitted ? `<button class="btn btn-primary" style="width:100%" id="submitMockBtn">Submit Exam</button>` : ''}
        </aside>
      </div>
    `;

    renderMath(app);

    app.querySelectorAll('[data-jump]').forEach(btn => {
      btn.addEventListener('click', () => {
        const idx = parseInt(btn.dataset.jump, 10);
        s.currentIdx = idx;
        const target = document.getElementById(`mock-q-${idx}`);
        if (target) target.scrollIntoView({ behavior: 'smooth', block: 'center' });
      });
    });

    app.querySelectorAll('[data-flag]').forEach(btn => {
      btn.addEventListener('click', () => {
        const qid = btn.dataset.flag;
        s.flagged[qid] = !s.flagged[qid];
        saveState();
        renderMock();
      });
    });

    app.querySelectorAll('[data-mock-qid]').forEach(btn => {
      btn.addEventListener('click', () => {
        const qid = btn.dataset.mockQid;
        const opt = btn.dataset.mockOpt;
        s.answers[qid] = opt;
        if (s.paused && !s.submitted) {
          s.paused = false;
          startMockTimer();
        }
        saveState();
        renderMock();
      });
    });

    const toggleBtn = document.getElementById('toggleMockTimerBtn');
    if (toggleBtn) {
      toggleBtn.addEventListener('click', () => {
        s.paused = !s.paused;
        saveState();
        if (s.paused) stopMockTimer();
        else startMockTimer();
        toggleBtn.textContent = s.paused ? 'Start timer' : 'Pause';
      });
    }

    const submitBtn = document.getElementById('submitMockBtn');
    if (submitBtn) {
      submitBtn.addEventListener('click', () => {
        const msg = answeredCount < questions.length
          ? `You answered ${answeredCount}/${questions.length}. Submit exam now?`
          : 'Submit your mock exam and view your score?';
        if (confirm(msg)) submitMock();
      });
    }

    const resetBtn = document.getElementById('resetMockBtn');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        if (!confirm('Reset this mock exam attempt?')) return;
        stopMockTimer();
        state.mockSession = null;
        saveState();
        renderMock();
      });
    }

    const retakeBtn = document.getElementById('retakeMockBtn');
    if (retakeBtn) {
      retakeBtn.addEventListener('click', () => {
        state.mockSession = null;
        saveState();
        renderMock();
      });
    }

    if (!s.submitted && !s.paused) startMockTimer();
  }

  // ---------- Router ----------
  function router() {
    closeMobileSidebar();
    const rawHash = location.hash || '#/';
    const [pathPart, qs] = rawHash.split('?');
    const queryParams = new URLSearchParams(qs || '');

    if (pathPart !== '#/mock') stopMockTimer();

    if (pathPart === '#/' || pathPart === '#' || pathPart === '') {
      renderDashboard();
    } else if (pathPart.startsWith('#/ref/')) {
      const refId = pathPart.slice('#/ref/'.length);
      state.lastRoute = rawHash;
      saveState();
      renderReference(refId);
    } else if (pathPart.startsWith('#/week/')) {
      const parts = pathPart.slice('#/week/'.length).split('/');
      const weekId = parts[0];
      const tab = parts[1] || 'notes';
      state.lastRoute = pathPart;
      saveState();
      renderWeek(weekId, tab, queryParams);
    } else if (pathPart === '#/mock') {
      renderMock(queryParams);
    } else if (pathPart === '#/review') {
      renderReview();
    } else {
      renderDashboard();
    }

    renderSidebar(pathPart || '#/');
    window.scrollTo({ top: 0 });
  }

  // ---------- Search Modal ----------
  const searchModal = document.getElementById('searchModal');
  const searchInput = document.getElementById('searchInput');
  const searchResults = document.getElementById('searchResults');

  function openSearch() {
    searchModal.hidden = false;
    searchInput.value = '';
    runSearch('');
    setTimeout(() => searchInput.focus(), 20);
  }

  function closeSearch() {
    searchModal.hidden = true;
  }

  function runSearch(q) {
    const query = q.trim().toLowerCase();
    const terms = query.split(/\s+/).filter(Boolean);
    let matches;

    if (!terms.length) {
      matches = DATA.search.slice(0, 10);
    } else {
      matches = DATA.search
        .map(item => {
          const titleLow = item.title.toLowerCase();
          let score = 0;
          for (const t of terms) {
            if (titleLow.includes(t)) score += 5;
            else if (item.text.includes(t)) score += 1;
            else return null;
          }
          return { item, score };
        })
        .filter(Boolean)
        .sort((a, b) => b.score - a.score)
        .slice(0, 20)
        .map(x => x.item);
    }

    if (!matches.length) {
      searchResults.innerHTML = `<div class="empty-state" style="border:none;padding:24px"><p>No results for "${esc(q)}"</p></div>`;
      return;
    }

    searchResults.innerHTML = matches.map(m => `
      <a href="${m.route}" class="search-result">
        <div class="search-result-top">
          <span class="search-result-title">${esc(m.title)}</span>
          <span class="tag">${esc(m.kind)}</span>
        </div>
        <div class="search-result-snippet">${esc(m.snippet)}</div>
      </a>
    `).join('');

    searchResults.querySelectorAll('.search-result').forEach(a => {
      a.addEventListener('click', closeSearch);
    });
  }

  // ---------- Pomodoro ----------
  const pomoModal = document.getElementById('pomoModal');
  const pomoDisplay = document.getElementById('pomoDisplay');
  const pomoClock = document.getElementById('pomoClock');
  const pomoBtn = document.getElementById('pomoBtn');
  const pomoStartBtn = document.getElementById('pomoStartBtn');

  function updatePomoUI() {
    const txt = formatTime(pomoRemaining);
    pomoDisplay.textContent = txt;
    pomoClock.textContent = txt;
    pomoBtn.classList.toggle('running', pomoRunning);
    pomoStartBtn.textContent = pomoRunning ? 'Pause' : 'Start';
  }

  function setPomoMode(mode) {
    pomoMode = mode;
    pomoRunning = false;
    clearInterval(pomoInterval);
    pomoRemaining = mode === 'short' ? 5 * 60 : mode === 'long' ? 15 * 60 : 25 * 60;
    document.querySelectorAll('[data-pomo-mode]').forEach(b => b.classList.toggle('active', b.dataset.pomoMode === mode));
    updatePomoUI();
  }

  // ---------- Theme Toggle ----------
  function syncThemeUI() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const label = document.getElementById('themePillLabel');
    if (label) label.textContent = isDark ? 'Light' : 'Dark';
  }

  function toggleTheme() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const next = isDark ? 'light' : 'dark';
    if (next === 'dark') document.documentElement.setAttribute('data-theme', 'dark');
    else document.documentElement.removeAttribute('data-theme');
    try { localStorage.setItem('ccds_theme', next); } catch (e) {}
    syncThemeUI();
  }

  // ---------- Event Wiring ----------
  document.getElementById('themeToggleBtn').addEventListener('click', toggleTheme);
  const topbarThemeBtn = document.getElementById('topbarThemeBtn');
  if (topbarThemeBtn) topbarThemeBtn.addEventListener('click', toggleTheme);
  syncThemeUI();

  document.getElementById('openSidebarBtn').addEventListener('click', () => {
    document.getElementById('sidebar').classList.add('open');
    document.getElementById('sidebarBackdrop').classList.add('open');
  });
  document.getElementById('closeSidebarBtn').addEventListener('click', closeMobileSidebar);
  document.getElementById('sidebarBackdrop').addEventListener('click', closeMobileSidebar);

  document.getElementById('searchTrigger').addEventListener('click', openSearch);
  searchInput.addEventListener('input', () => runSearch(searchInput.value));
  searchModal.addEventListener('click', (e) => { if (e.target === searchModal) closeSearch(); });

  pomoBtn.addEventListener('click', () => { pomoModal.hidden = false; });
  document.getElementById('closePomoBtn').addEventListener('click', () => { pomoModal.hidden = true; });
  pomoModal.addEventListener('click', (e) => { if (e.target === pomoModal) pomoModal.hidden = true; });
  document.querySelectorAll('[data-pomo-mode]').forEach(btn => {
    btn.addEventListener('click', () => setPomoMode(btn.dataset.pomoMode));
  });
  pomoStartBtn.addEventListener('click', () => {
    pomoRunning = !pomoRunning;
    if (pomoRunning) {
      pomoInterval = setInterval(() => {
        pomoRemaining = Math.max(0, pomoRemaining - 1);
        updatePomoUI();
        if (pomoRemaining === 0) {
          clearInterval(pomoInterval);
          pomoRunning = false;
          updatePomoUI();
          showToast(pomoMode === 'focus' ? 'Focus session done! Take a short break.' : 'Break finished — ready to study!');
        }
      }, 1000);
    } else {
      clearInterval(pomoInterval);
    }
    updatePomoUI();
  });
  document.getElementById('pomoResetBtn').addEventListener('click', () => setPomoMode(pomoMode));

  // Settings modal
  const settingsModal = document.getElementById('settingsModal');
  document.getElementById('settingsBtn').addEventListener('click', () => { settingsModal.hidden = false; });
  document.getElementById('closeSettingsBtn').addEventListener('click', () => { settingsModal.hidden = true; });
  settingsModal.addEventListener('click', (e) => { if (e.target === settingsModal) settingsModal.hidden = true; });

  document.getElementById('fontDownBtn').addEventListener('click', () => {
    state.readerScale = Math.max(0.85, +(state.readerScale - 0.05).toFixed(2));
    applyReaderScale(); saveState();
  });
  document.getElementById('fontResetBtn').addEventListener('click', () => {
    state.readerScale = 1;
    applyReaderScale(); saveState();
  });
  document.getElementById('fontUpBtn').addEventListener('click', () => {
    state.readerScale = Math.min(1.25, +(state.readerScale + 0.05).toFixed(2));
    applyReaderScale(); saveState();
  });

  document.getElementById('exportBtn').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'ccds-study-progress.json';
    a.click();
    showToast('Progress exported');
  });

  document.getElementById('importInput').addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(reader.result);
        state = Object.assign(structuredClone(DEFAULT_STATE), parsed);
        saveState();
        applyReaderScale();
        router();
        settingsModal.hidden = true;
        showToast('Progress imported');
      } catch (err) {
        showToast('Invalid JSON file');
      }
    };
    reader.readAsText(file);
  });

  document.getElementById('resetProgressBtn').addEventListener('click', () => {
    if (!confirm('Reset ALL progress, quiz answers, bookmarks, and mock history?')) return;
    state = structuredClone(DEFAULT_STATE);
    saveState();
    applyReaderScale();
    settingsModal.hidden = true;
    router();
    showToast('All progress reset');
  });

  // Keyboard shortcuts
  document.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (searchModal.hidden) openSearch(); else closeSearch();
    } else if (e.key === 'Escape') {
      closeSearch();
      pomoModal.hidden = true;
      settingsModal.hidden = true;
    } else if (e.key === '/' && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'TEXTAREA') {
      e.preventDefault();
      openSearch();
    }
  });

  window.addEventListener('hashchange', router);

  // Re-render math after KaTeX deferred script loads
  window.addEventListener('load', () => {
    renderMath(document.getElementById('app'));
  });

  applyReaderScale();
  updatePomoUI();
  router();
})();
