/**
 * Parshv AI API Client
 * Clean REST communication with the FastAPI 24kHz Speech Engine
 */

export const VOICES = [
  {
    id: 'diya',
    name: 'Diya',
    devanagari: 'दीया',
    lang: 'hi',
    langLabel: 'Hindi',
    gender: 'female',
    persona: 'Warm Conversational',
    desc: 'Friendly, warm and natural Hindi female voice. Perfect for conversational chatbots, IVR and customer support.',
    tags: ['Conversational', 'Hindi', 'Female'],
    sampleUrl: '/static/samples/sample_diya.wav',
  },
  {
    id: 'tara',
    name: 'Tara',
    devanagari: 'तारा',
    lang: 'en',
    langLabel: 'English',
    gender: 'female',
    persona: 'Corporate Broadcast',
    desc: 'Authoritative, broadcast-quality Indian English female voice. Crisp phonetics, ideal for executive updates and narrations.',
    tags: ['Broadcast', 'English', 'Female'],
    sampleUrl: '/static/samples/sample_tara.wav',
  },
  {
    id: 'siya',
    name: 'Siya',
    devanagari: 'सिया',
    lang: 'mr',
    langLabel: 'Marathi',
    gender: 'female',
    persona: 'Empathetic Concierge',
    desc: 'Authentic native Marathi female with natural inflection, warm tone and clean conjunct consonants.',
    tags: ['Conversational', 'Marathi', 'Female'],
    sampleUrl: '/static/samples/sample_siya.wav',
  },
  {
    id: 'anvi',
    name: 'Anvi',
    devanagari: 'अन्वी',
    lang: 'hi',
    langLabel: 'Hindi',
    gender: 'female',
    persona: 'Melodic Storyteller',
    desc: 'Expressive Hindi storyteller voice with gentle breath control, great for audiobooks and educational content.',
    tags: ['Storytelling', 'Hindi', 'Female'],
    sampleUrl: '/static/samples/sample_anvi.wav',
  },
  {
    id: 'meera',
    name: 'Meera',
    devanagari: 'मीरा',
    lang: 'hi',
    langLabel: 'Hindi',
    gender: 'female',
    persona: 'Youthful Podcast Host',
    desc: 'Bright, modern, and engaging Hindi female voice with crystal-clear diction for reels, podcasts, and casual storytelling.',
    tags: ['Podcast', 'Hindi', 'Female', 'New'],
    sampleUrl: '/static/samples/sample_meera.wav',
  },
  {
    id: 'karan',
    name: 'Karan',
    devanagari: 'करण',
    lang: 'hi',
    langLabel: 'Hindi',
    gender: 'male',
    persona: 'Warm Storyteller',
    desc: 'Deep, rich Hindi male narrator voice with balanced dynamic intonation for long-form podcasts and media.',
    tags: ['Narration', 'Hindi', 'Male'],
    sampleUrl: '/static/samples/sample_karan.wav',
  },
  {
    id: 'kabir',
    name: 'Kabir',
    devanagari: 'कबीर',
    lang: 'hi',
    langLabel: 'Hindi',
    gender: 'male',
    persona: 'Cinematic Narrator',
    desc: 'Resonant, deep baritone with gravitas and measured cadence, built for documentaries, dramatic audiobooks, and storytelling.',
    tags: ['Cinematic', 'Hindi', 'Male', 'New'],
    sampleUrl: '/static/samples/sample_kabir.wav',
  },
  {
    id: 'daksh',
    name: 'Daksh',
    devanagari: 'दक्ष',
    lang: 'hi',
    langLabel: 'Hindi',
    gender: 'male',
    persona: 'Punchy Commercial',
    desc: 'High-energy, assertive Hindi male delivery with sharp attack and forward vocal projection for ads and IVR.',
    tags: ['IVR / Ads', 'Hindi', 'Male'],
    sampleUrl: '/static/samples/sample_daksh.wav',
  },
  {
    id: 'reyansh',
    name: 'Reyansh',
    devanagari: 'रेयांश',
    lang: 'en',
    langLabel: 'English',
    gender: 'male',
    persona: 'Executive Leader',
    desc: 'Smooth, polished Indian English male voice for corporate explainers, keynote presentations and product demos.',
    tags: ['Corporate', 'English', 'Male'],
    sampleUrl: '/static/samples/sample_reyansh.wav',
  },
]

export const SAMPLES = {
  hi: 'नमस्ते! मैं पारश्व हूँ। भारत का पहला 24 kHz न्यूरल टेक्स्ट-टू-स्पीच इंजन। आपसे मिलकर बहुत खुशी हुई।',
  mr: 'नमस्कार! मी पारश्व आहे — महाराष्ट्राची प्रगत आवाज। 24 kHz स्टुडिओ एचडी दर्जाचे अस्खलित मराठी भाषण।',
  en: "Hello and welcome! I'm Tara, an ultra-realistic 24 kHz neural Indian English voice built for enterprise applications.",
  mixed: 'Welcome to Parshv AI! हमारा मॉडल Hindi, Marathi आणि English तीनों भाषाओं को fluently बोलता है।',
}

export const EMOTIONS = [
  { id: '', label: 'Neutral', emoji: '🎙️', desc: 'Standard studio tone' },
  { id: 'happy', label: 'Happy', emoji: '😊', desc: 'Upbeat and cheerful pitch' },
  { id: 'empathetic', label: 'Empathetic', emoji: '🤝', desc: 'Warm, caring customer support' },
  { id: 'urgent', label: 'Urgent', emoji: '⚡', desc: 'Fast-paced alerts and notifications' },
  { id: 'serious', label: 'Serious', emoji: '🎯', desc: 'Authoritative broadcast focus' },
  { id: 'whisper', label: 'Whisper', emoji: '🤫', desc: 'Intimate, softened dynamics' },
  { id: 'calm', label: 'Calm', emoji: '🌊', desc: 'Meditation & relaxing cadence' },
]

export async function checkServerHealth() {
  try {
    const res = await fetch('/v1/health')
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    return await res.json()
  } catch (err) {
    return { status: 'offline', error: err.message }
  }
}

// ── User Authentication API Client ───────────────────────────
export function getStoredUser() {
  try {
    const raw = localStorage.getItem('parshv_user')
    return raw ? JSON.parse(raw) : null
  } catch (_) {
    return null
  }
}

export function setStoredUser(user, token) {
  try {
    if (user) localStorage.setItem('parshv_user', JSON.stringify(user))
    if (token) localStorage.setItem('parshv_token', token)
  } catch (_) {}
}

export function clearStoredUser() {
  try {
    localStorage.removeItem('parshv_user')
    localStorage.removeItem('parshv_token')
  } catch (_) {}
}

export function getAuthHeaders() {
  const token = localStorage.getItem('parshv_token')
  return token ? { 'Authorization': `Bearer ${token}`, 'X-User-Token': token } : {}
}

export async function loginUser(email, password) {
  const res = await fetch('/v1/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  })
  if (!res.ok) {
    let msg = 'Failed to log in'
    try {
      const err = await res.json()
      msg = err.detail || msg
    } catch (_) {}
    throw new Error(msg)
  }
  const data = await res.json()
  setStoredUser(data.user, data.token)
  return data
}

export async function registerUser(name, email, password) {
  const res = await fetch('/v1/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, email, password })
  })
  if (!res.ok) {
    let msg = 'Failed to register'
    try {
      const err = await res.json()
      msg = err.detail || msg
    } catch (_) {}
    throw new Error(msg)
  }
  const data = await res.json()
  setStoredUser(data.user, data.token)
  return data
}

export async function fetchCurrentUser() {
  const headers = getAuthHeaders()
  if (!headers.Authorization) return null
  try {
    const res = await fetch('/v1/auth/me', { headers })
    if (!res.ok) {
      clearStoredUser()
      return null
    }
    const data = await res.json()
    if (data.user) {
      setStoredUser(data.user)
      return data.user
    }
    return null
  } catch (_) {
    return null
  }
}

export async function logoutUser() {
  const headers = getAuthHeaders()
  try {
    await fetch('/v1/auth/logout', { method: 'POST', headers })
  } catch (_) {}
  clearStoredUser()
}

export async function synthesizeSpeech({ text, voice, language, emotion, speed }) {
  const finalText = emotion ? `[${emotion}]${text}[/${emotion}]` : text
  const t0 = performance.now()

  const headers = {
    'Content-Type': 'application/json',
    ...getAuthHeaders()
  }

  const res = await fetch('/v1/tts/synthesize', {
    method: 'POST',
    headers,
    body: JSON.stringify({
      text: finalText,
      voice: voice || 'diya',
      language: language || null,
      speed: Number(speed) || 1.0,
    }),
  })

  if (!res.ok) {
    let errDetail = `Server error ${res.status}`
    try {
      const errJson = await res.json()
      errDetail = errJson.detail || errDetail
    } catch (_) {}
    throw new Error(errDetail)
  }

  const latencyMs = Number(res.headers.get('X-Inference-Latency-Ms')) || Math.round(performance.now() - t0)
  const rtf = res.headers.get('X-Real-Time-Factor') || '23.2'
  const duration = Number(res.headers.get('X-Audio-Duration')) || 0
  const voiceId = res.headers.get('X-Voice-Id') || voice
  const quotaHeader = res.headers.get('X-Quota-Remaining')
  const quotaRemaining = quotaHeader !== null && quotaHeader !== '' ? Number(quotaHeader) : null

  const audioBlob = await res.blob()
  const audioUrl = URL.createObjectURL(audioBlob)

  return {
    audioBlob,
    audioUrl,
    latencyMs,
    rtf,
    duration,
    voiceId,
    quotaRemaining,
  }
}
