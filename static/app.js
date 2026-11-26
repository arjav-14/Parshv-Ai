/* ============================================================
   Parshv AI — Studio App Logic
   ============================================================ */

// ── Voice catalog ────────────────────────────────────────────
const VOICES = [
  { id: 'tara',    name: 'Tara',    lang: 'EN', gender: '♀', desc: 'Crisp broadcast English with a confident, authoritative tone.', tags: ['Broadcast', 'English', 'Female'] },
  { id: 'reyansh', name: 'Reyansh', lang: 'EN', gender: '♂', desc: 'Warm, clear English narration — great for explainers and docs.', tags: ['Narration', 'English', 'Male'] },
  { id: 'diya',    name: 'Diya',    lang: 'HI', gender: '♀', desc: 'Natural conversational Hindi — warm and expressive.', tags: ['Conversational', 'Hindi', 'Female'] },
  { id: 'anvi',    name: 'Anvi',    lang: 'HI', gender: '♀', desc: 'Smooth Hindi storyteller with a melodic quality.', tags: ['Storytelling', 'Hindi', 'Female'] },
  { id: 'karan',   name: 'Karan',   lang: 'HI', gender: '♂', desc: 'Rich, warm Hindi male voice — great for long-form content.', tags: ['Long-form', 'Hindi', 'Male'] },
  { id: 'daksh',   name: 'Daksh',   lang: 'HI', gender: '♂', desc: 'Clear, assertive Hindi male — IVR and customer support.', tags: ['IVR', 'Hindi', 'Male'] },
  { id: 'siya',    name: 'Siya',    lang: 'MR', gender: '♀', desc: 'Authentic Marathi female with natural prosody.', tags: ['Marathi', 'Conversational', 'Female'] },
];

const SAMPLES = {
  hi:    'नमस्ते! मैं परश्व हूँ। भारत की पहली 24 kHz neural TTS engine। आपसे मिलकर बहुत खुशी हुई।',
  mr:    'नमस्कार! मी परश्व आहे — महाराष्ट्राची आवाज। आमची neural TTS engine 24 kHz HD दर्जाचे आवाज तयार करते।',
  en:    'Hello! I\'m Parshv — India\'s first 24 kHz neural text-to-speech engine. Built for Hindi, Marathi, and English.',
  mixed: 'Welcome to Parshv AI! हमारा platform Hindi, Marathi आणि English तिन्ही भाषांमध्ये बोलतो।',
};

let selectedVoice = 'diya';
let apiKey = '';

// ── Init ─────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  renderVoiceGrid();
  renderVoicesCatalog();
  setupCharCounter();
  setupSpeedSlider();
  loadApiKey();
  checkHealth();
});

// ── API Key ───────────────────────────────────────────────────
function loadApiKey() {
  // Try local storage first; if none, fetch the key list from server
  apiKey = localStorage.getItem('parshv_api_key') || '';
  if (!apiKey) {
    fetch('/v1/admin/keys')
      .then(r => r.json())
      .then(d => {
        const active = (d.keys || []).find(k => k.status === 'active');
        if (active) {
          apiKey = active.key;
          localStorage.setItem('parshv_api_key', apiKey);
        }
      })
      .catch(() => {}); // silent — API key may not be needed for local
  }
}

// ── Health check ──────────────────────────────────────────────
function checkHealth() {
  const dot   = document.getElementById('status-dot');
  const label = document.getElementById('status-label');

  fetch('/v1/health')
    .then(r => r.json())
    .then(d => {
      dot.className = 'status-dot online';
      label.textContent = `Online · ${d.hardware || 'GPU'} · ${d.voices_count} voices`;
    })
    .catch(() => {
      dot.className = 'status-dot offline';
      label.textContent = 'Offline';
    });
}

// ── Voice grid (studio) ───────────────────────────────────────
function renderVoiceGrid() {
  const grid = document.getElementById('voice-grid');
  grid.innerHTML = '';
  VOICES.forEach(v => {
    const chip = document.createElement('div');
    chip.className = 'voice-chip' + (v.id === selectedVoice ? ' active' : '');
    chip.dataset.id = v.id;
    chip.innerHTML = `
      <span class="vc-gender">${v.gender === '♀' ? '👩' : '👨'}</span>
      <span class="vc-name">${v.name}</span>
      <span class="vc-lang">${v.lang}</span>
    `;
    chip.addEventListener('click', () => selectVoice(v.id));
    grid.appendChild(chip);
  });
}

function selectVoice(id) {
  selectedVoice = id;
  document.querySelectorAll('.voice-chip').forEach(c => {
    c.classList.toggle('active', c.dataset.id === id);
  });
}

// ── Voice catalog (full section) ──────────────────────────────
function renderVoicesCatalog() {
  const grid = document.getElementById('voices-catalog');
  grid.innerHTML = '';
  VOICES.forEach(v => {
    const card = document.createElement('div');
    card.className = 'voice-card';
    card.innerHTML = `
      <div class="vc-top">
        <div class="vc-avatar">${v.gender === '♀' ? '👩' : '👨'}</div>
        <div class="vc-info">
          <div class="vc-title">${v.name}</div>
          <div class="vc-subtitle">${v.lang} · ${v.gender === '♀' ? 'Female' : 'Male'}</div>
        </div>
      </div>
      <p class="vc-desc">${v.desc}</p>
      <div class="vc-tags">${v.tags.map(t => `<span class="vc-tag">${t}</span>`).join('')}</div>
      <button class="try-voice-btn" onclick="tryVoice('${v.id}')">▶ Try this voice</button>
    `;
    grid.appendChild(card);
  });
}

function tryVoice(id) {
  selectVoice(id);
  renderVoiceGrid();
  document.getElementById('studio').scrollIntoView({ behavior: 'smooth' });
}

// ── Char counter ──────────────────────────────────────────────
function setupCharCounter() {
  const ta = document.getElementById('tts-text');
  const cc = document.getElementById('char-count');
  ta.addEventListener('input', () => {
    cc.textContent = `${ta.value.length} / 500`;
    cc.style.color = ta.value.length > 450 ? '#f59e0b' : '';
  });
}

// ── Speed slider ──────────────────────────────────────────────
function setupSpeedSlider() {
  const sl   = document.getElementById('speed-range');
  const disp = document.getElementById('speed-display');
  sl.addEventListener('input', () => {
    disp.textContent = parseFloat(sl.value).toFixed(2) + '×';
  });
}

// ── Sample text ───────────────────────────────────────────────
function setSample(lang) {
  const ta = document.getElementById('tts-text');
  ta.value = SAMPLES[lang] || '';
  ta.dispatchEvent(new Event('input'));

  // Auto-set language dropdown
  const langSel = document.getElementById('lang-select');
  if (lang !== 'mixed') langSel.value = lang;
  else langSel.value = '';

  // Auto-select a matching voice
  if (lang === 'hi' || lang === 'mixed') selectVoice('diya');
  else if (lang === 'mr') selectVoice('siya');
  else if (lang === 'en') selectVoice('tara');
  renderVoiceGrid();
}

// ── Synthesize ────────────────────────────────────────────────
async function synthesize() {
  const text     = document.getElementById('tts-text').value.trim();
  const language = document.getElementById('lang-select').value || null;
  const emotion  = document.getElementById('emotion-select').value;
  const speed    = parseFloat(document.getElementById('speed-range').value);
  const btn      = document.getElementById('synthesize-btn');
  const label    = document.getElementById('btn-label');
  const errBanner = document.getElementById('error-banner');
  const audioOut  = document.getElementById('audio-output');
  const audioMeta = document.getElementById('audio-meta');
  const dlLink    = document.getElementById('download-link');

  if (!text) {
    showError('Please enter some text first.');
    return;
  }

  // Wrap text with emotion tags if selected
  const finalText = emotion ? `[${emotion}]${text}[/${emotion}]` : text;

  // Loading state
  btn.disabled = true;
  label.innerHTML = '<span class="spinner"></span>Synthesizing…';
  errBanner.style.display = 'none';
  audioOut.style.display = 'none';

  const headers = {
    'Content-Type': 'application/json',
  };
  if (apiKey) headers['Authorization'] = `Bearer ${apiKey}`;

  const t0 = performance.now();

  try {
    const res = await fetch('/v1/tts/synthesize', {
      method: 'POST',
      headers,
      body: JSON.stringify({
        text: finalText,
        language,
        voice: selectedVoice,
        speed,
      }),
    });

    if (!res.ok) {
      let detail = `Error ${res.status}`;
      try {
        const j = await res.json();
        detail = j.detail || detail;
      } catch (_) {}

      // If 401, try auto-fetching a new key
      if (res.status === 401) {
        await loadApiKey();
        detail += '. Refreshed API key — please try again.';
      }
      throw new Error(detail);
    }

    const latMs   = res.headers.get('X-Inference-Latency-Ms') || Math.round(performance.now() - t0);
    const rtf     = res.headers.get('X-Real-Time-Factor') || '—';
    const dur     = res.headers.get('X-Audio-Duration') || '—';
    const voiceId = res.headers.get('X-Voice-Id') || selectedVoice;

    const blob = await res.blob();
    const url  = URL.createObjectURL(blob);

    const player = document.getElementById('audio-player');
    player.src = url;
    player.play();

    dlLink.href = url;
    dlLink.download = `parshv_${voiceId}_${Date.now()}.wav`;

    const durStr = dur !== '—' ? `${parseFloat(dur).toFixed(1)}s audio` : '';
    audioMeta.textContent = `⚡ ${latMs} ms · ${rtf}× real-time · ${durStr} · ${voiceId} · 24 kHz`;

    audioOut.style.display = 'flex';
    audioOut.style.flexDirection = 'column';

  } catch (err) {
    showError(err.message || 'Synthesis failed. Check the server.');
  } finally {
    btn.disabled = false;
    label.textContent = '▶ Synthesize';
  }
}

function showError(msg) {
  const el = document.getElementById('error-banner');
  el.textContent = '⚠ ' + msg;
  el.style.display = 'block';
}

// ── Copy code ─────────────────────────────────────────────────
function copyCode() {
  const code = document.getElementById('code-block').textContent;
  navigator.clipboard.writeText(code).then(() => {
    const btn = document.querySelector('.copy-btn');
    const orig = btn.textContent;
    btn.textContent = 'Copied!';
    setTimeout(() => { btn.textContent = orig; }, 1500);
  });
}
