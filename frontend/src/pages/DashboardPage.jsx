import React, { useState, useEffect } from 'react'
import { Key, Copy, Check, Plus, RefreshCw, Activity, ShieldCheck, Zap } from 'lucide-react'

export default function DashboardPage({ credits, onOpenTopup }) {
  const [keys, setKeys] = useState([])
  const [loading, setLoading] = useState(false)
  const [newKeyName, setNewKeyName] = useState('')
  const [copiedKey, setCopiedKey] = useState(null)
  const [createdKey, setCreatedKey] = useState(null)

  useEffect(() => {
    fetchKeys()
  }, [])

  async function fetchKeys() {
    setLoading(true)
    try {
      const res = await fetch('/v1/admin/keys')
      if (res.ok) {
        const data = await res.json()
        setKeys(data.keys || [])
      }
    } catch (_) {}
    setLoading(false)
  }

  async function handleCreateKey(e) {
    e.preventDefault()
    if (!newKeyName.trim()) return

    try {
      const res = await fetch('/v1/admin/keys', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: newKeyName, quota: 500000 })
      })
      if (res.ok) {
        const data = await res.json()
        setCreatedKey(data.key)
        setNewKeyName('')
        fetchKeys()
      }
    } catch (_) {}
  }

  function copyToClipboard(val, id) {
    navigator.clipboard.writeText(val)
    setCopiedKey(id)
    setTimeout(() => setCopiedKey(null), 2000)
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-12">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between mb-8 gap-4">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-amber-600">Developer Portal</span>
          <h1 className="text-3xl font-extrabold text-zinc-950 mt-1">API Keys & Character Quota</h1>
          <p className="text-zinc-600 text-sm mt-1">
            Manage your live API credentials and monitor real-time character balance.
          </p>
        </div>

        <button
          onClick={onOpenTopup}
          className="px-4 py-2 rounded-lg text-xs font-bold bg-amber-600 hover:bg-amber-700 text-white transition flex items-center gap-1.5 self-start sm:self-auto shadow-xs"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>+ Topup Characters</span>
        </button>
      </div>

      {/* Quota overview cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-8">
        <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
          <span className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">Available Quota</span>
          <div className="mt-2 flex items-baseline gap-1">
            <span className="text-2xl font-black text-amber-600">{Math.round(credits || 0).toLocaleString()}</span>
            <span className="text-xs text-zinc-400">characters</span>
          </div>
          <span className="text-[11px] text-zinc-500 mt-1 block">Free public beta quota balance</span>
        </div>

        <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
          <span className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">Active API Keys</span>
          <div className="mt-2 flex items-baseline gap-1">
            <span className="text-2xl font-black text-zinc-900">{keys.filter(k => k.status === 'active').length}</span>
            <span className="text-xs text-zinc-400">keys</span>
          </div>
          <span className="text-[11px] text-emerald-700 font-medium mt-1 block">All endpoints authorized</span>
        </div>

        <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
          <span className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">Inference Speed</span>
          <div className="mt-2 flex items-baseline gap-1">
            <span className="text-2xl font-black text-emerald-600">23.2×</span>
            <span className="text-xs text-zinc-400">realtime</span>
          </div>
          <span className="text-[11px] text-zinc-500 mt-1 block">Average latency: 310 ms</span>
        </div>
      </div>

      {/* Create Key Form */}
      <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs mb-8">
        <h2 className="font-bold text-sm text-zinc-900 mb-3 flex items-center gap-2">
          <Key className="w-4 h-4 text-amber-600" />
          Create New Live Key
        </h2>
        <form onSubmit={handleCreateKey} className="flex flex-col sm:flex-row gap-3">
          <input
            type="text"
            placeholder="Key label (e.g. Telephony IVR Client, Mobile App)"
            value={newKeyName}
            onChange={(e) => setNewKeyName(e.target.value)}
            className="flex-1 px-3 py-2 text-xs bg-zinc-50 border border-zinc-300 rounded-lg text-zinc-900 focus:outline-none focus:border-amber-600"
          />
          <button
            type="submit"
            className="px-5 py-2 rounded-lg text-xs font-bold bg-zinc-900 hover:bg-black text-white transition whitespace-nowrap shadow-xs"
          >
            Generate Key
          </button>
        </form>

        {createdKey && (
          <div className="mt-4 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-xs flex items-center justify-between">
            <span className="font-mono text-emerald-900 break-all">{createdKey}</span>
            <button
              onClick={() => copyToClipboard(createdKey, 'new')}
              className="ml-2 px-2.5 py-1 rounded bg-emerald-600 text-white font-bold text-[11px] flex items-center gap-1 flex-shrink-0"
            >
              {copiedKey === 'new' ? 'Copied' : 'Copy'}
            </button>
          </div>
        )}
      </div>

      {/* API Keys Table */}
      <div className="bg-white rounded-2xl border border-zinc-200 shadow-2xs overflow-hidden">
        <div className="px-6 py-4 border-b border-zinc-200 flex items-center justify-between">
          <h2 className="font-bold text-sm text-zinc-900">Your API Keys</h2>
          <button
            onClick={fetchKeys}
            className="text-xs text-zinc-500 hover:text-zinc-800 flex items-center gap-1"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-zinc-50 text-zinc-500 border-b border-zinc-200 font-semibold uppercase tracking-wider text-[10px]">
              <tr>
                <th className="px-6 py-3">Label</th>
                <th className="px-6 py-3">Key Token</th>
                <th className="px-6 py-3">Used / Quota</th>
                <th className="px-6 py-3">Status</th>
                <th className="px-6 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-zinc-100">
              {keys.map((k) => (
                <tr key={k.id} className="hover:bg-zinc-50/50">
                  <td className="px-6 py-3.5 font-bold text-zinc-900">{k.name}</td>
                  <td className="px-6 py-3.5 font-mono text-zinc-600">{k.key_prefix || k.key?.slice(0, 16) + '...'}</td>
                  <td className="px-6 py-3.5 text-zinc-600">
                    {k.used.toLocaleString()} / {k.quota.toLocaleString()}
                  </td>
                  <td className="px-6 py-3.5">
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                      {k.status}
                    </span>
                  </td>
                  <td className="px-6 py-3.5 text-right">
                    <button
                      onClick={() => copyToClipboard(k.key, k.id)}
                      className="px-2.5 py-1 rounded bg-zinc-100 hover:bg-zinc-200 text-zinc-700 font-semibold text-[11px] inline-flex items-center gap-1"
                    >
                      {copiedKey === k.id ? <Check className="w-3 h-3 text-emerald-600" /> : <Copy className="w-3 h-3" />}
                      <span>{copiedKey === k.id ? 'Copied' : 'Copy'}</span>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
