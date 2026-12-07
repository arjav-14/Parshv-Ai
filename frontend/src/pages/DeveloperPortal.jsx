import React, { useState, useEffect } from 'react'
import { 
  Key, Copy, Check, Plus, RefreshCw, Terminal, Code2, 
  Activity, ShieldCheck, Zap, ExternalLink, Play, Radio, 
  Layers, HardDrive, PhoneCall, Sparkles, BookOpen, AlertCircle
} from 'lucide-react'
import { VOICES, getAuthHeaders } from '../api.js'

export default function DeveloperPortal({ credits, onOpenTopup, initialTab = 'overview', currentUser, onOpenAuth }) {
  const [activeTab, setActiveTab] = useState(initialTab)
  
  useEffect(() => {
    if (initialTab) setActiveTab(initialTab)
  }, [initialTab])
  const [keys, setKeys] = useState([])
  const [loadingKeys, setLoadingKeys] = useState(false)
  const [newKeyName, setNewKeyName] = useState('')
  const [newKeyQuota, setNewKeyQuota] = useState(500000)
  const [copiedId, setCopiedId] = useState(null)
  const [createdKeyToken, setCreatedKeyToken] = useState(null)
  const [selectedSdkLang, setSelectedSdkLang] = useState('python')
  const [selectedVoice, setSelectedVoice] = useState('diya')
  const [testText, setTestText] = useState('नमस्ते! पारश्व एआई में आपका स्वागत है।')
  const [testLoading, setTestLoading] = useState(false)
  const [testAudioUrl, setTestAudioUrl] = useState(null)
  const [testLatency, setTestLatency] = useState(null)
  const [testError, setTestError] = useState(null)

  const [auditLogs, setAuditLogs] = useState([])

  useEffect(() => {
    if (currentUser) {
      fetchKeys()
      fetchAuditLogs()
    } else {
      setKeys([])
      setAuditLogs([])
    }
  }, [currentUser])

  async function fetchKeys() {
    setLoadingKeys(true)
    try {
      const res = await fetch('/v1/user/keys', { headers: getAuthHeaders() })
      if (res.ok) {
        const data = await res.json()
        setKeys(data.keys || [])
      }
    } catch (_) {}
    setLoadingKeys(false)
  }

  async function fetchAuditLogs() {
    try {
      const res = await fetch('/v1/user/usage', { headers: getAuthHeaders() })
      if (res.ok) {
        const data = await res.json()
        setAuditLogs(data.history || [])
      }
    } catch (_) {}
  }

  async function handleCreateKey(e) {
    e.preventDefault()
    if (!currentUser && onOpenAuth) {
      onOpenAuth()
      return
    }
    if (!newKeyName.trim()) return

    try {
      const res = await fetch('/v1/user/keys', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
        body: JSON.stringify({ name: newKeyName, quota: Number(newKeyQuota) })
      })
      if (res.ok) {
        const data = await res.json()
        setCreatedKeyToken(data.key)
        setNewKeyName('')
        fetchKeys()
      }
    } catch (_) {}
  }

  async function handleRevokeKey(keyId) {
    if (!confirm(`Revoke API key ${keyId}?`)) return
    try {
      const res = await fetch(`/v1/user/keys/${keyId}`, {
        method: 'DELETE',
        headers: getAuthHeaders()
      })
      if (res.ok) fetchKeys()
    } catch (_) {}
  }

  function copyToClipboard(val, id) {
    navigator.clipboard.writeText(val)
    setCopiedId(id)
    setTimeout(() => setCopiedId(null), 2000)
  }

  // Active key token & base URL for code generation
  const realActiveKey = keys.find(k => k.status === 'active')?.key
  const activeKeyStr = realActiveKey || 'parshv_live_xxxxxxxxxxxxxxxxxxxx'
  const baseUrl = typeof window !== 'undefined' ? window.location.origin : 'https://parshv-ai.onrender.com'
  const selectedVoiceLang = VOICES.find(v => v.id === selectedVoice)?.lang || 'hi'

  // Code snippets (Supporting standard REST formats)
  const codeSnippets = {
    python: `# Install: pip install requests
import requests

url = "${baseUrl}/v1/tts/synthesize"
headers = {
    "api-subscription-key": "${activeKeyStr}",
    "Content-Type": "application/json"
}
payload = {
    "text": "${testText}",
    "voice": "${selectedVoice}",
    "language": "${selectedVoiceLang}",
    "speed": 1.0
}

response = requests.post(url, headers=headers, json=payload)

with open("parshv_speech.wav", "wb") as f:
    f.write(response.content)

print(f"Latency: {response.headers.get('X-Inference-Latency-Ms')} ms")
print(f"Real-Time Factor: {response.headers.get('X-Real-Time-Factor')}x")`,

    curl: `curl -X POST "${baseUrl}/v1/tts/synthesize" \\
  -H "api-subscription-key: ${activeKeyStr}" \\
  -H "Content-Type: application/json" \\
  -d '{
    "inputs": ["${testText}"],
    "target_language_code": "${selectedVoiceLang}-IN",
    "speaker": "${selectedVoice}",
    "pace": 1.0
  }' \\
  --output parshv_output.wav`,

    javascript: `// Install: npm install axios
import axios from 'axios';
import fs from 'fs';

const response = await axios.post(
  '${baseUrl}/v1/tts/synthesize',
  {
    text: "${testText}",
    voice: "${selectedVoice}",
    language: "${selectedVoiceLang}",
    speed: 1.0
  },
  {
    headers: {
      'api-subscription-key': '${activeKeyStr}',
      'Content-Type': 'application/json'
    },
    responseType: 'arraybuffer'
  }
);

fs.writeFileSync('output.wav', Buffer.from(response.data));
console.log('Audio saved! Latency:', response.headers['x-inference-latency-ms'], 'ms');`
  }

  // Interactive Test Run
  async function runInteractiveTest() {
    if (!currentUser && !realActiveKey) {
      if (onOpenAuth) onOpenAuth()
      return
    }
    setTestLoading(true)
    setTestError(null)
    setTestAudioUrl(null)
    const t0 = performance.now()

    try {
      const reqHeaders = { 'Content-Type': 'application/json', ...getAuthHeaders() }
      if (realActiveKey && !reqHeaders.Authorization) {
        reqHeaders['api-subscription-key'] = realActiveKey
      }
      const res = await fetch('/v1/tts/synthesize', {
        method: 'POST',
        headers: reqHeaders,
        body: JSON.stringify({
          text: testText,
          voice: selectedVoice,
          language: selectedVoiceLang,
          speed: 1.0
        })
      })

      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(err.detail || `HTTP Error ${res.status}`)
      }

      const lat = res.headers.get('X-Inference-Latency-Ms') || Math.round(performance.now() - t0)
      setTestLatency(lat)

      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      setTestAudioUrl(url)
      fetchAuditLogs()
    } catch (err) {
      setTestError(err.message || 'API call failed')
    } finally {
      setTestLoading(false)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-10">
      
      {/* Top Banner Header */}
      <div className="flex flex-col md:flex-row md:items-end justify-between pb-6 mb-6 border-b border-zinc-200 gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold text-orange-800 bg-orange-50 border border-orange-200/80 mb-2 shadow-2xs">
            <Terminal className="w-3.5 h-3.5 text-orange-600" />
            Parshv Developer Platform
          </div>
          <h1 className="text-3xl sm:text-4xl font-black text-zinc-950 tracking-tight">
            Developer Portal & API Console
          </h1>
          <p className="text-zinc-600 text-sm mt-1 max-w-2xl">
            Ultra-fast REST and low-latency PCM streaming speech APIs for Indian languages.
          </p>
        </div>

        <div className="flex items-center gap-2.5 self-start md:self-auto">
          <a
            href="/docs"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold btn-modern-secondary shadow-2xs"
          >
            <BookOpen className="w-3.5 h-3.5 text-zinc-600" />
            <span>Interactive Swagger (/docs)</span>
            <ExternalLink className="w-3 h-3 text-zinc-400" />
          </a>
          <button
            onClick={onOpenTopup}
            className="px-4 py-2 rounded-xl text-xs font-bold btn-modern-primary shadow-xs"
          >
            + Request Quota
          </button>
        </div>
      </div>

      {/* Sub-navigation Tabs */}
      <div className="flex items-center gap-1 p-1 rounded-2xl bg-zinc-100/90 border border-zinc-200 mb-8 overflow-x-auto">
        {[
          { id: 'overview', label: 'Overview & Quota', icon: <Activity className="w-3.5 h-3.5" /> },
          { id: 'apikeys', label: 'API Keys', icon: <Key className="w-3.5 h-3.5" /> },
          { id: 'playground', label: 'SDK Code Generator', icon: <Code2 className="w-3.5 h-3.5" /> },
          { id: 'logs', label: 'Request Audit Logs', icon: <Radio className="w-3.5 h-3.5" /> },
          { id: 'telephony', label: 'Audio Streaming Guide', icon: <Radio className="w-3.5 h-3.5" /> }
        ].map((tab) => (
          <button
            key={tab.id}
            type="button"
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold whitespace-nowrap transition-all ${
              activeTab === tab.id
                ? 'bg-white text-zinc-950 shadow-xs border border-zinc-200/80'
                : 'text-zinc-600 hover:text-zinc-950 hover:bg-white/40'
            }`}
          >
            {tab.icon}
            <span>{tab.label}</span>
          </button>
        ))}
      </div>

      {/* ─────────────────────────────────────────────────────────
          TAB 1: OVERVIEW & QUOTA
          ───────────────────────────────────────────────────────── */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          
          {/* Top Metrics Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
              <span className="text-xs font-bold text-zinc-500 uppercase tracking-wider">Character Quota</span>
              <div className="mt-2 flex items-baseline gap-1.5">
                <span className="text-3xl font-black text-orange-600">{Math.round(credits || 0).toLocaleString()}</span>
                <span className="text-xs text-zinc-400 font-medium">chars</span>
              </div>
              <span className="text-[11px] text-zinc-500 mt-1 block">≈ {Math.max(1, Math.round((credits || 0) / 750))} mins of 24 kHz speech</span>
            </div>

            <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
              <span className="text-xs font-bold text-zinc-500 uppercase tracking-wider">Active Keys</span>
              <div className="mt-2 flex items-baseline gap-1.5">
                <span className="text-3xl font-black text-zinc-950">{keys.filter(k => k.status === 'active').length}</span>
                <span className="text-xs text-zinc-400 font-medium">tokens</span>
              </div>
              <span className="text-[11px] text-emerald-700 font-bold mt-1 block">100% Authorized</span>
            </div>

            <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
              <span className="text-xs font-bold text-zinc-500 uppercase tracking-wider">Avg Latency</span>
              <div className="mt-2 flex items-baseline gap-1.5">
                <span className="text-3xl font-black text-emerald-600">310 ms</span>
                <span className="text-xs text-zinc-400 font-medium">TTFA</span>
              </div>
              <span className="text-[11px] text-zinc-500 mt-1 block">23.2× faster than realtime</span>
            </div>

            <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
              <span className="text-xs font-bold text-zinc-500 uppercase tracking-wider">Public Beta Quota</span>
              <div className="mt-2 flex items-baseline gap-1.5">
                <span className="text-3xl font-black text-orange-600">Free</span>
                <span className="text-xs text-zinc-400 font-medium">On Request</span>
              </div>
              <span className="text-[11px] text-zinc-500 mt-1 block">Complimentary allocation for developers</span>
            </div>
          </div>

          {/* Universal Integration Callout */}
          <div className="p-6 rounded-2xl bg-gradient-to-r from-orange-50/80 via-white to-amber-50/80 border border-orange-200/80 shadow-2xs">
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
              <div>
                <span className="inline-block text-[10px] font-extrabold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-orange-100 text-orange-800 border border-orange-200 mb-2">
                  Flexible Integration
                </span>
                <h3 className="font-bold text-base text-zinc-950">Seamless REST & Streaming Endpoints</h3>
                <p className="text-xs text-zinc-600 mt-1 max-w-2xl leading-relaxed">
                  Parshv supports standard Bearer authentication as well as <code className="font-mono bg-white px-1 py-0.5 rounded border border-zinc-200 text-orange-700">api-subscription-key</code>, structured JSON payloads, and direct binary PCM chunks for telephony bots.
                </p>
              </div>
              <button
                onClick={() => {
                  setActiveTab('playground')
                  setSelectedSdkLang('python')
                }}
                className="px-4 py-2 rounded-xl text-xs font-bold btn-modern-primary whitespace-nowrap shadow-xs"
              >
                View SDK Code
              </button>
            </div>
          </div>

          {/* Quick API Endpoints Table */}
          <div className="bg-white rounded-2xl border border-zinc-200 shadow-2xs overflow-hidden">
            <div className="px-6 py-4 border-b border-zinc-200 bg-zinc-50 flex items-center justify-between">
              <h3 className="font-bold text-sm text-zinc-950">Active Production API Endpoints</h3>
              <span className="text-xs font-mono text-zinc-500">Base URL: {baseUrl}</span>
            </div>
            <div className="divide-y divide-zinc-100 text-xs">
              <div className="p-4 sm:px-6 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div className="flex items-center gap-3">
                  <span className="font-mono font-black text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded border border-emerald-200">
                    POST
                  </span>
                  <div>
                    <span className="font-mono font-bold text-zinc-950">/v1/tts/synthesize</span>
                    <span className="text-zinc-500 text-xs ml-2">or <code className="font-mono text-orange-700">/text-to-speech</code></span>
                    <p className="text-zinc-500 text-[11px] mt-0.5">High-speed 24 kHz WAV synthesis with emotion control</p>
                  </div>
                </div>
                <span className="text-zinc-400 font-mono text-[11px]">audio/wav</span>
              </div>

              <div className="p-4 sm:px-6 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div className="flex items-center gap-3">
                  <span className="font-mono font-black text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded border border-emerald-200">
                    POST
                  </span>
                  <div>
                    <span className="font-mono font-bold text-zinc-950">/v1/tts/stream</span>
                    <p className="text-zinc-500 text-[11px] mt-0.5">Low-latency chunked PCM streaming (TTFA &lt; 120ms)</p>
                  </div>
                </div>
                <span className="text-zinc-400 font-mono text-[11px]">audio/pcm;rate=24000</span>
              </div>

              <div className="p-4 sm:px-6 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div className="flex items-center gap-3">
                  <span className="font-mono font-black text-blue-700 bg-blue-50 px-2.5 py-1 rounded border border-blue-200">
                    GET
                  </span>
                  <div>
                    <span className="font-mono font-bold text-zinc-950">/v1/voices</span>
                    <p className="text-zinc-500 text-[11px] mt-0.5">Returns available voice catalog metadata</p>
                  </div>
                </div>
                <span className="text-zinc-400 font-mono text-[11px]">application/json</span>
              </div>

              <div className="p-4 sm:px-6 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div className="flex items-center gap-3">
                  <span className="font-mono font-black text-blue-700 bg-blue-50 px-2.5 py-1 rounded border border-blue-200">
                    GET
                  </span>
                  <div>
                    <span className="font-mono font-bold text-zinc-950">/v1/health</span>
                    <p className="text-zinc-500 text-[11px] mt-0.5">Hardware diagnostics, VRAM & GPU status</p>
                  </div>
                </div>
                <span className="text-zinc-400 font-mono text-[11px]">application/json</span>
              </div>
            </div>
          </div>

        </div>
      )}

      {/* ─────────────────────────────────────────────────────────
          TAB 2: API KEYS
          ───────────────────────────────────────────────────────── */}
      {activeTab === 'apikeys' && (
        <div className="space-y-6">
          
          {/* Create Key Card */}
          <div className="p-6 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
            <h3 className="font-bold text-base text-zinc-950 mb-1 flex items-center gap-2">
              <Key className="w-4 h-4 text-orange-600" />
              Generate New API Key
            </h3>
            <p className="text-xs text-zinc-500 mb-4">
              API keys carry full administrative privileges. Keep them secret and never expose them in client-side code.
            </p>

            <form onSubmit={handleCreateKey} className="flex flex-col sm:flex-row gap-3">
              <input
                type="text"
                placeholder="Key label (e.g. Swiggy Telephony Voicebot, Web Client)"
                value={newKeyName}
                onChange={(e) => setNewKeyName(e.target.value)}
                className="flex-1 px-3.5 py-2 text-xs bg-zinc-50 border border-zinc-300 rounded-xl text-zinc-900 focus:outline-none focus:border-orange-600"
              />
              <select
                value={newKeyQuota}
                onChange={(e) => setNewKeyQuota(e.target.value)}
                className="px-3.5 py-2 text-xs bg-zinc-50 border border-zinc-300 rounded-xl text-zinc-900 focus:outline-none focus:border-orange-600 cursor-pointer"
              >
                <option value={100000}>100,000 chars quota</option>
                <option value={500000}>500,000 chars quota</option>
                <option value={1000000}>1,000,000 chars quota</option>
                <option value={5000000}>5,000,000 chars quota</option>
              </select>
              <button
                type="submit"
                className="px-5 py-2 rounded-xl text-xs font-bold btn-modern-primary whitespace-nowrap shadow-xs"
              >
                Generate Key
              </button>
            </form>

            {createdKeyToken && (
              <div className="mt-4 p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-xs animate-in fade-in">
                <div className="flex items-center justify-between mb-1.5">
                  <span className="font-bold text-emerald-900">New Secret Key Generated:</span>
                  <button
                    onClick={() => copyToClipboard(createdKeyToken, 'new_token')}
                    className="px-2.5 py-1 rounded-lg bg-emerald-600 text-white font-bold text-[11px] flex items-center gap-1"
                  >
                    {copiedId === 'new_token' ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                    <span>{copiedId === 'new_token' ? 'Copied!' : 'Copy Key'}</span>
                  </button>
                </div>
                <div className="font-mono text-emerald-800 break-all bg-white/70 p-2 rounded border border-emerald-200">
                  {createdKeyToken}
                </div>
                <span className="text-[11px] text-emerald-700 mt-1.5 block">
                  Copy this key now. For your security, the full token cannot be retrieved once this page refreshes.
                </span>
              </div>
            )}
          </div>

          {/* Keys Table */}
          <div className="bg-white rounded-2xl border border-zinc-200 shadow-2xs overflow-hidden">
            <div className="px-6 py-4 border-b border-zinc-200 flex items-center justify-between">
              <h3 className="font-bold text-sm text-zinc-950">Active API Keys</h3>
              <button
                onClick={fetchKeys}
                className="text-xs text-zinc-500 hover:text-zinc-800 flex items-center gap-1"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${loadingKeys ? 'animate-spin' : ''}`} />
                <span>Refresh</span>
              </button>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-zinc-50 text-zinc-500 border-b border-zinc-200 font-semibold uppercase tracking-wider text-[10px]">
                  <tr>
                    <th className="px-6 py-3">Key Label</th>
                    <th className="px-6 py-3">Token Prefix</th>
                    <th className="px-6 py-3">Usage Progress</th>
                    <th className="px-6 py-3">Status</th>
                    <th className="px-6 py-3 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-zinc-100">
                  {keys.map((k) => {
                    const pct = Math.min(100, Math.round((k.used / Math.max(1, k.quota)) * 100))
                    return (
                      <tr key={k.id} className="hover:bg-zinc-50/50">
                        <td className="px-6 py-4 font-bold text-zinc-900">{k.name}</td>
                        <td className="px-6 py-4 font-mono text-zinc-600">{k.key_prefix || k.key?.slice(0, 16) + '...'}</td>
                        <td className="px-6 py-4">
                          <div className="w-48">
                            <div className="flex justify-between text-[11px] mb-1 text-zinc-600">
                              <span>{k.used.toLocaleString()}</span>
                              <span className="font-mono text-zinc-400">{k.quota.toLocaleString()}</span>
                            </div>
                            <div className="w-full h-1.5 bg-zinc-100 rounded-full overflow-hidden">
                              <div className="h-full bg-orange-600 rounded-full" style={{ width: `${pct}%` }} />
                            </div>
                          </div>
                        </td>
                        <td className="px-6 py-4">
                          <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold border ${
                            k.status === 'active'
                              ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                              : 'bg-red-50 text-red-700 border-red-200'
                          }`}>
                            {k.status}
                          </span>
                        </td>
                        <td className="px-6 py-4 text-right space-x-2">
                          <button
                            onClick={() => copyToClipboard(k.key, k.id)}
                            className="px-3 py-1 rounded-lg btn-modern-secondary text-[11px] font-semibold inline-flex items-center gap-1"
                          >
                            {copiedId === k.id ? <Check className="w-3 h-3 text-emerald-600" /> : <Copy className="w-3 h-3" />}
                            <span>{copiedId === k.id ? 'Copied' : 'Copy'}</span>
                          </button>
                          {k.status === 'active' && (
                            <button
                              onClick={() => handleRevokeKey(k.id)}
                              className="px-2.5 py-1 rounded-lg bg-red-50 hover:bg-red-100 text-red-700 border border-red-200 text-[11px] font-semibold"
                            >
                              Revoke
                            </button>
                          )}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          </div>

        </div>
      )}

      {/* ─────────────────────────────────────────────────────────
          TAB 3: SDK CODE GENERATOR & INTERACTIVE PLAYGROUND
          ───────────────────────────────────────────────────────── */}
      {activeTab === 'playground' && (
        <div className="space-y-6">
          
          {/* Interactive Tester & Code Viewer */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            
            {/* Left: Request Parameters (5 cols) */}
            <div className="lg:col-span-5 p-6 rounded-2xl bg-white border border-zinc-200 shadow-2xs flex flex-col justify-between">
              <div>
                <h3 className="font-bold text-sm text-zinc-950 mb-4 flex items-center gap-2">
                  <Play className="w-4 h-4 text-orange-600" />
                  Live API Request Builder
                </h3>

                <div className="space-y-4 text-xs">
                  <div>
                    <label className="block font-bold text-zinc-700 mb-1">Speaker / Voice Persona</label>
                    <select
                      value={selectedVoice}
                      onChange={(e) => setSelectedVoice(e.target.value)}
                      className="w-full px-3 py-2 bg-zinc-50 border border-zinc-300 rounded-xl text-zinc-900 focus:outline-none focus:border-orange-600 cursor-pointer"
                    >
                      {VOICES.map((v) => (
                        <option key={v.id} value={v.id}>
                          {v.name} ({v.devanagari}) — {v.langLabel} {v.persona}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block font-bold text-zinc-700 mb-1">Input Text Payload</label>
                    <textarea
                      rows={3}
                      value={testText}
                      onChange={(e) => setTestText(e.target.value)}
                      className="w-full p-2.5 bg-zinc-50 border border-zinc-300 rounded-xl text-zinc-900 focus:outline-none focus:border-orange-600 resize-none font-sans"
                    />
                  </div>

                  <div>
                    <label className="block font-bold text-zinc-700 mb-1">Selected Authentication Token</label>
                    <input
                      type="text"
                      readOnly
                      value={activeKeyStr}
                      className="w-full px-3 py-2 font-mono text-[11px] bg-zinc-100 border border-zinc-200 rounded-xl text-zinc-600 select-all"
                    />
                  </div>
                </div>
              </div>

              {/* Action test button */}
              <div className="mt-6 pt-4 border-t border-zinc-100">
                <button
                  type="button"
                  onClick={runInteractiveTest}
                  disabled={testLoading}
                  className="w-full py-2.5 rounded-xl text-xs font-bold btn-modern-primary flex items-center justify-center gap-2 disabled:opacity-50"
                >
                  {testLoading ? (
                    <span>Executing Inference...</span>
                  ) : (
                    <>
                      <Zap className="w-3.5 h-3.5" />
                      <span>Send Live Request (Test Audio)</span>
                    </>
                  )}
                </button>

                {testError && (
                  <div className="mt-3 p-2.5 rounded-lg bg-red-50 border border-red-200 text-red-700 text-xs flex items-center gap-2">
                    <AlertCircle className="w-4 h-4 flex-shrink-0" />
                    <span>{testError}</span>
                  </div>
                )}

                {testAudioUrl && (
                  <div className="mt-4 p-3 rounded-xl bg-orange-50 border border-orange-200">
                    <div className="flex items-center justify-between text-xs text-orange-950 font-bold mb-2">
                      <span>Live Response (200 OK)</span>
                      <span className="font-mono text-orange-700">{testLatency} ms</span>
                    </div>
                    <audio src={testAudioUrl} controls autoPlay className="w-full h-8" />
                  </div>
                )}
              </div>
            </div>

            {/* Right: Code Generator Tabs (7 cols) */}
            <div className="lg:col-span-7 rounded-2xl border border-zinc-200 bg-white shadow-2xs overflow-hidden flex flex-col">
              
              {/* SDK Tabs */}
              <div className="flex items-center justify-between px-4 py-3 bg-zinc-50 border-b border-zinc-200">
                <div className="flex items-center gap-1">
                  {[
                    { id: 'python', label: 'Python' },
                    { id: 'curl', label: 'cURL' },
                    { id: 'javascript', label: 'Node.js' }
                  ].map((tab) => (
                    <button
                      key={tab.id}
                      onClick={() => setSelectedSdkLang(tab.id)}
                      className={`px-3 py-1 rounded-lg text-xs font-bold transition-all ${
                        selectedSdkLang === tab.id
                          ? 'bg-white text-zinc-950 shadow-2xs border border-zinc-200'
                          : 'text-zinc-600 hover:text-zinc-950 hover:bg-zinc-200/50'
                      }`}
                    >
                      {tab.label}
                    </button>
                  ))}
                </div>

                <button
                  onClick={() => copyToClipboard(codeSnippets[selectedSdkLang], 'code_copy')}
                  className="px-3 py-1 rounded-lg text-xs font-bold btn-modern-secondary flex items-center gap-1"
                >
                  {copiedId === 'code_copy' ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                  <span>{copiedId === 'code_copy' ? 'Copied!' : 'Copy Code'}</span>
                </button>
              </div>

              {/* Code Pre Box */}
              <div className="p-4 bg-zinc-950 text-zinc-200 font-mono text-xs overflow-x-auto leading-relaxed flex-1">
                <pre>{codeSnippets[selectedSdkLang]}</pre>
              </div>

            </div>

          </div>

        </div>
      )}

      {/* ─────────────────────────────────────────────────────────
          TAB 4: REQUEST AUDIT LOGS
          ───────────────────────────────────────────────────────── */}
      {activeTab === 'logs' && (
        <div className="bg-white rounded-2xl border border-zinc-200 shadow-2xs overflow-hidden">
          <div className="px-6 py-4 border-b border-zinc-200 flex items-center justify-between">
            <h3 className="font-bold text-sm text-zinc-950">Live Request Audit Trail</h3>
            <button
              onClick={fetchAuditLogs}
              className="text-xs text-zinc-500 hover:text-zinc-800 flex items-center gap-1"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Refresh Logs</span>
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-zinc-50 text-zinc-500 border-b border-zinc-200 font-semibold uppercase tracking-wider text-[10px]">
                <tr>
                  <th className="px-6 py-3">Request ID</th>
                  <th className="px-6 py-3">Timestamp</th>
                  <th className="px-6 py-3">Speaker & Language</th>
                  <th className="px-6 py-3">Characters</th>
                  <th className="px-6 py-3">Latency</th>
                  <th className="px-6 py-3">RTF Factor</th>
                  <th className="px-6 py-3 text-right">HTTP Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-100">
                {auditLogs.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="px-6 py-8 text-center text-zinc-400">
                      {currentUser ? 'No requests logged yet. Generate speech in Studio to see live telemetry.' : 'Sign in to view your API request history.'}
                    </td>
                  </tr>
                ) : (
                  auditLogs.map((l, idx) => (
                    <tr key={idx} className="hover:bg-zinc-50/50">
                      <td className="px-6 py-3.5 font-mono text-zinc-500">{l.id}</td>
                      <td className="px-6 py-3.5 text-zinc-600">{l.timestamp || l.time || 'now'}</td>
                      <td className="px-6 py-3.5 font-bold text-zinc-900">{l.voice}</td>
                      <td className="px-6 py-3.5 text-zinc-700">{l.characters ?? l.char_count ?? l.chars ?? 0} chars</td>
                      <td className="px-6 py-3.5 font-mono text-orange-600 font-bold">{l.latency_ms ? `${l.latency_ms} ms` : l.latency}</td>
                      <td className="px-6 py-3.5 text-zinc-600">{l.rtf}</td>
                      <td className="px-6 py-3.5 text-right">
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                          {l.status || '200 OK'}
                        </span>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* ─────────────────────────────────────────────────────────
          TAB 5: AUDIO STREAMING GUIDE
          ───────────────────────────────────────────────────────── */}
      {activeTab === 'telephony' && (
        <div className="space-y-6">
          <div className="p-6 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
            <h3 className="font-bold text-base text-zinc-950 mb-2 flex items-center gap-2">
              <Radio className="w-5 h-5 text-orange-600" />
              Low-Latency Audio Streaming Guide (/v1/tts/stream)
            </h3>
            <p className="text-xs text-zinc-600 leading-relaxed max-w-3xl mb-6">
              Parshv provides real-time chunked audio streaming over HTTP. As each clause is synthesized, 24 kHz 16-bit PCM chunks are flushed immediately to your application with sub-120ms time-to-first-audio.
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              
              <div className="p-5 rounded-xl bg-zinc-50 border border-zinc-200">
                <h4 className="font-bold text-sm text-zinc-900 mb-2">Python Streaming Client</h4>
                <p className="text-xs text-zinc-600 leading-relaxed mb-3">
                  Consume raw 24 kHz PCM audio chunks as they arrive:
                </p>
                <div className="p-3 bg-zinc-900 rounded-lg text-zinc-100 font-mono text-[11px] leading-relaxed overflow-x-auto">
                  <pre>{`import requests

url = "${baseUrl}/v1/tts/stream"
headers = {"api-subscription-key": "${activeKeyStr}"}
payload = {
    "text": "नमस्ते! यह लाइव स्ट्रीमिंग ऑडियो है।",
    "voice": "diya",
    "language": "hi"
}

with requests.post(url, headers=headers, json=payload, stream=True) as r:
    for chunk in r.iter_content(chunk_size=4096):
        if chunk:
            # Play or stream chunk directly
            process_audio_chunk(chunk)`}</pre>
                </div>
              </div>

              <div className="p-5 rounded-xl bg-zinc-50 border border-zinc-200">
                <h4 className="font-bold text-sm text-zinc-900 mb-2">Indian Number & Currency Verbalizer</h4>
                <p className="text-xs text-zinc-600 leading-relaxed mb-3">
                  Parshv automatically expands numbers, currencies, and dates into full natural phonetics before speech generation:
                </p>
                <ul className="space-y-2.5 text-xs text-zinc-700">
                  <li className="flex items-start gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-orange-600 mt-1"></span>
                    <span><strong>₹1,450.50</strong> ➔ <em>"एक हज़ार चार सौ पचास रुपये पचास पैसे"</em></span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-orange-600 mt-1"></span>
                    <span><strong>9876543210</strong> ➔ <em>"नौ आठ सात छह पाँच चार तीन दो एक शून्य"</em></span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-orange-600 mt-1"></span>
                    <span><strong>25-11-2026</strong> ➔ <em>"पच्चीस नवंबर दो हज़ार छब्बीस"</em></span>
                  </li>
                </ul>
              </div>

            </div>
          </div>
        </div>
      )}

    </div>
  )
}
