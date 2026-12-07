import React, { useState, useEffect } from 'react'
import { 
  ShieldCheck, CheckCircle2, Clock, Check, X, RefreshCw, Key, 
  Cpu, Activity, HardDrive, User, Mail, Plus, AlertCircle, Trash2,
  Copy, Users, MessageSquare, Lock, Edit3
} from 'lucide-react'
import { getAuthHeaders } from '../api.js'

export default function AdminDashboard({ currentUser, onOpenAuth }) {
  const [activeTab, setActiveTab] = useState('requests')
  const [quotaRequests, setQuotaRequests] = useState([])
  const [loadingRequests, setLoadingRequests] = useState(false)
  const [approvingId, setApprovingId] = useState(null)
  const [approvalMessage, setApprovalMessage] = useState(null)
  const [customGrant, setCustomGrant] = useState({})

  const [keys, setKeys] = useState([])
  const [loadingKeys, setLoadingKeys] = useState(false)
  const [newKeyName, setNewKeyName] = useState('')
  const [newKeyQuota, setNewKeyQuota] = useState(500000)
  const [createdKeyToken, setCreatedKeyToken] = useState(null)
  const [copiedKey, setCopiedKey] = useState(null)

  const [telemetry, setTelemetry] = useState(null)
  const [logs, setLogs] = useState([])
  const [usersList, setUsersList] = useState([])
  const [inquiries, setInquiries] = useState([])
  const [editingCredits, setEditingCredits] = useState({})

  const isAdmin = currentUser?.role === 'admin'

  useEffect(() => {
    if (isAdmin) {
      refreshAll()
    }
  }, [isAdmin])

  function refreshAll() {
    fetchQuotaRequests()
    fetchKeys()
    fetchTelemetry()
    fetchLogs()
    fetchUsers()
    fetchInquiries()
  }

  async function fetchQuotaRequests() {
    setLoadingRequests(true)
    try {
      const res = await fetch('/v1/admin/quota-requests', { headers: getAuthHeaders() })
      if (res.ok) {
        const data = await res.json()
        setQuotaRequests(data.requests || [])
      }
    } catch (_) {}
    setLoadingRequests(false)
  }

  async function handleApprove(requestId) {
    setApprovingId(requestId)
    setApprovalMessage(null)
    const grant = customGrant[requestId] ? Number(customGrant[requestId]) : undefined

    try {
      const url = `/v1/admin/quota-requests/${requestId}/approve${grant ? `?grant_chars=${grant}` : ''}`
      const res = await fetch(url, { method: 'POST', headers: getAuthHeaders() })
      const data = await res.json()
      if (res.ok) {
        setApprovalMessage({ type: 'success', text: data.message })
        fetchQuotaRequests()
        fetchUsers()
      } else {
        setApprovalMessage({ type: 'error', text: data.detail || 'Failed to approve request' })
      }
    } catch (e) {
      setApprovalMessage({ type: 'error', text: 'Network error approving request.' })
    } finally {
      setApprovingId(null)
    }
  }

  async function handleReject(requestId) {
    setApprovingId(requestId)
    setApprovalMessage(null)
    try {
      const res = await fetch(`/v1/admin/quota-requests/${requestId}/reject`, {
        method: 'POST',
        headers: getAuthHeaders()
      })
      const data = await res.json()
      if (res.ok) {
        setApprovalMessage({ type: 'success', text: data.message })
        fetchQuotaRequests()
      } else {
        setApprovalMessage({ type: 'error', text: data.detail || 'Failed to reject request' })
      }
    } catch (e) {
      setApprovalMessage({ type: 'error', text: 'Network error rejecting request.' })
    } finally {
      setApprovingId(null)
    }
  }

  async function fetchKeys() {
    setLoadingKeys(true)
    try {
      const res = await fetch('/v1/admin/keys', { headers: getAuthHeaders() })
      if (res.ok) {
        const data = await res.json()
        setKeys(data.keys || [])
      }
    } catch (_) {}
    setLoadingKeys(false)
  }

  async function handleCreateKey(e) {
    e.preventDefault()
    if (!newKeyName.trim()) return

    try {
      const res = await fetch('/v1/admin/keys', {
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
    if (!confirm(`Are you sure you want to revoke key ${keyId}?`)) return
    try {
      const res = await fetch(`/v1/admin/keys/${keyId}`, {
        method: 'DELETE',
        headers: getAuthHeaders()
      })
      if (res.ok) fetchKeys()
    } catch (_) {}
  }

  async function fetchTelemetry() {
    try {
      const res = await fetch('/v1/admin/telemetry', { headers: getAuthHeaders() })
      if (res.ok) {
        const data = await res.json()
        setTelemetry(data)
      }
    } catch (_) {}
  }

  async function fetchLogs() {
    try {
      const res = await fetch('/v1/admin/logs', { headers: getAuthHeaders() })
      if (res.ok) {
        const data = await res.json()
        setLogs(data.logs || [])
      }
    } catch (_) {}
  }

  async function fetchUsers() {
    try {
      const res = await fetch('/v1/admin/users', { headers: getAuthHeaders() })
      if (res.ok) {
        const data = await res.json()
        setUsersList(data.users || [])
      }
    } catch (_) {}
  }

  async function fetchInquiries() {
    try {
      const res = await fetch('/v1/admin/inquiries', { headers: getAuthHeaders() })
      if (res.ok) {
        const data = await res.json()
        setInquiries(data.inquiries || [])
      }
    } catch (_) {}
  }

  async function handleUpdateUser(userId, payload) {
    setApprovalMessage(null)
    try {
      const res = await fetch(`/v1/admin/users/${userId}/update`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
        body: JSON.stringify(payload)
      })
      const data = await res.json()
      if (res.ok) {
        setApprovalMessage({ type: 'success', text: data.message })
        fetchUsers()
      } else {
        setApprovalMessage({ type: 'error', text: data.detail || 'Update failed.' })
      }
    } catch (_) {
      setApprovalMessage({ type: 'error', text: 'Network error updating user.' })
    }
  }

  function copyText(val, id) {
    navigator.clipboard.writeText(val)
    setCopiedKey(id)
    setTimeout(() => setCopiedKey(null), 2000)
  }

  if (!isAdmin) {
    return (
      <div className="max-w-xl mx-auto px-4 py-16 text-center">
        <div className="p-8 rounded-3xl bg-white border border-zinc-200 shadow-sm">
          <div className="w-12 h-12 rounded-2xl bg-orange-50 border border-orange-200 text-orange-600 flex items-center justify-center mx-auto mb-4">
            <Lock className="w-6 h-6" />
          </div>
          <h2 className="text-xl font-black text-zinc-950 mb-2">Administrator Access Required</h2>
          <p className="text-xs text-zinc-600 mb-6 leading-relaxed">
            {currentUser
              ? `Signed in as ${currentUser.email} (${currentUser.role}). Please sign in with an administrator account to access the Admin Console.`
              : 'Please sign in with your administrator credentials to manage quota requests, users, API keys, and server telemetry.'}
          </p>
          {onOpenAuth && (
            <button
              type="button"
              onClick={onOpenAuth}
              className="px-6 py-2.5 rounded-xl text-xs font-bold btn-modern-primary shadow-xs cursor-pointer"
            >
              Sign In as Administrator
            </button>
          )}
        </div>
      </div>
    )
  }

  const pendingCount = quotaRequests.filter(r => r.status === 'pending').length

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-6 mb-6 border-b border-zinc-200 gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold text-orange-800 bg-orange-50 border border-orange-200/80 mb-2">
            <ShieldCheck className="w-3.5 h-3.5 text-orange-600" />
            Parshv Master Control
          </div>
          <h1 className="text-2xl sm:text-3xl font-black text-zinc-950">
            Administrator Console
          </h1>
          <p className="text-xs text-zinc-500 mt-1">
            Review quota applications, manage registered users & credits, monitor GPU telemetry, and issue live API keys.
          </p>
        </div>

        <button
          onClick={refreshAll}
          className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold btn-modern-secondary self-start sm:self-auto shadow-2xs cursor-pointer"
        >
          <RefreshCw className="w-3.5 h-3.5 text-zinc-600" />
          <span>Refresh All</span>
        </button>
      </div>

      {approvalMessage && (
        <div className={`p-4 rounded-xl text-xs font-bold mb-6 flex items-center justify-between ${
          approvalMessage.type === 'success' 
            ? 'bg-emerald-50 text-emerald-800 border border-emerald-200' 
            : 'bg-red-50 text-red-800 border border-red-200'
        }`}>
          <span>{approvalMessage.text}</span>
          <button onClick={() => setApprovalMessage(null)} className="text-zinc-400 hover:text-zinc-600">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Navigation Tabs */}
      <div className="flex items-center gap-2 border-b border-zinc-200 pb-3 mb-6 overflow-x-auto">
        <button
          onClick={() => setActiveTab('requests')}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition whitespace-nowrap cursor-pointer ${
            activeTab === 'requests'
              ? 'bg-orange-600 text-white shadow-xs'
              : 'bg-zinc-100 text-zinc-600 hover:bg-zinc-200'
          }`}
        >
          <User className="w-3.5 h-3.5" />
          <span>Quota Applications</span>
          {pendingCount > 0 && (
            <span className="ml-1 px-1.5 py-0.5 rounded-full text-[10px] bg-white text-orange-700 font-extrabold">
              {pendingCount}
            </span>
          )}
        </button>

        <button
          onClick={() => setActiveTab('users')}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition whitespace-nowrap cursor-pointer ${
            activeTab === 'users'
              ? 'bg-orange-600 text-white shadow-xs'
              : 'bg-zinc-100 text-zinc-600 hover:bg-zinc-200'
          }`}
        >
          <Users className="w-3.5 h-3.5" />
          <span>Users & Credits ({usersList.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('keys')}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition whitespace-nowrap cursor-pointer ${
            activeTab === 'keys'
              ? 'bg-orange-600 text-white shadow-xs'
              : 'bg-zinc-100 text-zinc-600 hover:bg-zinc-200'
          }`}
        >
          <Key className="w-3.5 h-3.5" />
          <span>API Keys ({keys.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('telemetry')}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition whitespace-nowrap cursor-pointer ${
            activeTab === 'telemetry'
              ? 'bg-orange-600 text-white shadow-xs'
              : 'bg-zinc-100 text-zinc-600 hover:bg-zinc-200'
          }`}
        >
          <Cpu className="w-3.5 h-3.5" />
          <span>GPU & Telemetry</span>
        </button>

        <button
          onClick={() => setActiveTab('logs')}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition whitespace-nowrap cursor-pointer ${
            activeTab === 'logs'
              ? 'bg-orange-600 text-white shadow-xs'
              : 'bg-zinc-100 text-zinc-600 hover:bg-zinc-200'
          }`}
        >
          <Activity className="w-3.5 h-3.5" />
          <span>Inference Logs ({logs.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('inquiries')}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition whitespace-nowrap cursor-pointer ${
            activeTab === 'inquiries'
              ? 'bg-orange-600 text-white shadow-xs'
              : 'bg-zinc-100 text-zinc-600 hover:bg-zinc-200'
          }`}
        >
          <MessageSquare className="w-3.5 h-3.5" />
          <span>Inquiries ({inquiries.length})</span>
        </button>
      </div>

      {/* TAB 1: QUOTA APPLICATIONS */}
      {activeTab === 'requests' && (
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-extrabold uppercase tracking-wider text-zinc-800">
              Beta Access & Quota Requests
            </h2>
            <span className="text-xs text-zinc-500">
              Credits are only assigned when an admin approves.
            </span>
          </div>

          {loadingRequests ? (
            <div className="p-8 text-center text-xs text-zinc-400">Loading requests...</div>
          ) : quotaRequests.length === 0 ? (
            <div className="p-8 text-center bg-white border border-zinc-200 rounded-2xl text-xs text-zinc-500">
              No quota applications submitted yet.
            </div>
          ) : (
            <div className="space-y-3">
              {quotaRequests.map((req) => {
                const isPending = req.status === 'pending'
                const isRejected = req.status === 'rejected'
                return (
                  <div 
                    key={req.id} 
                    className={`p-5 rounded-2xl border bg-white shadow-2xs transition flex flex-col md:flex-row md:items-center justify-between gap-4 ${
                      isPending ? 'border-amber-300 ring-1 ring-amber-200/50' : 'border-zinc-200'
                    }`}
                  >
                    <div className="space-y-1.5 flex-1 min-w-0">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="font-mono text-[11px] font-bold text-zinc-500 bg-zinc-100 px-2 py-0.5 rounded-md">
                          {req.id}
                        </span>
                        <span className="font-extrabold text-sm text-zinc-950">{req.name}</span>
                        <span className="text-xs text-zinc-500 flex items-center gap-1">
                          <Mail className="w-3 h-3 text-zinc-400" />
                          {req.email}
                        </span>
                        <span className={`text-[10px] font-extrabold uppercase px-2 py-0.5 rounded-full ${
                          isPending 
                            ? 'bg-amber-100 text-amber-800 border border-amber-200'
                            : isRejected
                            ? 'bg-red-100 text-red-800 border border-red-200'
                            : 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                        }`}>
                          {isPending ? 'Pending Review' : isRejected ? 'Rejected' : 'Approved'}
                        </span>
                      </div>

                      <div className="text-xs text-zinc-700 flex flex-wrap items-center gap-3 pt-1">
                        <div><strong className="text-zinc-500">Use Case:</strong> {req.use_case}</div>
                        <div>
                          <strong className="text-zinc-500">Requested:</strong>{' '}
                          <span className="font-bold text-orange-600">{Number(req.requested_chars).toLocaleString()}</span> chars
                        </div>
                        {req.approved_amount && (
                          <div>
                            <strong className="text-zinc-500">Granted:</strong>{' '}
                            <span className="font-bold text-emerald-600">{Number(req.approved_amount).toLocaleString()}</span> chars
                          </div>
                        )}
                        <div className="text-[11px] text-zinc-400">Submitted: {req.created_at}</div>
                      </div>

                      {req.note && (
                        <p className="text-xs text-zinc-500 italic bg-zinc-50 p-2 rounded-lg border border-zinc-100 mt-2">
                          "{req.note}"
                        </p>
                      )}
                    </div>

                    <div className="flex items-center gap-2 shrink-0">
                      {isPending ? (
                        <div className="flex items-center gap-2">
                          <input
                            type="number"
                            placeholder={req.requested_chars}
                            defaultValue={req.requested_chars}
                            onChange={(e) => setCustomGrant({ ...customGrant, [req.id]: e.target.value })}
                            className="w-24 px-2 py-1.5 text-xs font-mono rounded-xl bg-zinc-50 border border-zinc-200 text-right focus:outline-none focus:ring-1 focus:ring-orange-500"
                            title="Characters to grant upon approval"
                          />
                          <button
                            disabled={approvingId === req.id}
                            onClick={() => handleApprove(req.id)}
                            className="px-3.5 py-2 rounded-xl text-xs font-bold bg-emerald-600 hover:bg-emerald-700 text-white transition flex items-center gap-1.5 shadow-xs disabled:opacity-50 cursor-pointer"
                          >
                            <CheckCircle2 className="w-3.5 h-3.5" />
                            <span>{approvingId === req.id ? 'Processing...' : 'Approve'}</span>
                          </button>
                          <button
                            disabled={approvingId === req.id}
                            onClick={() => handleReject(req.id)}
                            className="px-3 py-2 rounded-xl text-xs font-bold bg-red-50 hover:bg-red-100 text-red-700 border border-red-200 transition cursor-pointer"
                          >
                            Reject
                          </button>
                        </div>
                      ) : isRejected ? (
                        <div className="inline-flex items-center gap-1 text-xs font-bold text-red-700 bg-red-50 px-3 py-1.5 rounded-xl border border-red-200">
                          <X className="w-3.5 h-3.5" />
                          <span>Rejected</span>
                        </div>
                      ) : (
                        <div className="inline-flex items-center gap-1 text-xs font-bold text-emerald-700 bg-emerald-50 px-3 py-1.5 rounded-xl border border-emerald-200">
                          <Check className="w-3.5 h-3.5" />
                          <span>Approved & Credited</span>
                        </div>
                      )}
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>
      )}

      {/* TAB 2: USERS & CREDITS */}
      {activeTab === 'users' && (
        <div className="bg-white rounded-2xl border border-zinc-200 shadow-2xs overflow-hidden">
          <div className="px-6 py-4 border-b border-zinc-200 flex items-center justify-between">
            <h3 className="font-bold text-sm text-zinc-950">Registered Platform Accounts (Neon PostgreSQL)</h3>
            <span className="text-xs text-zinc-500">{usersList.length} accounts</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-zinc-50 text-zinc-500 border-b border-zinc-200 font-semibold uppercase tracking-wider text-[10px]">
                <tr>
                  <th className="px-5 py-3">User</th>
                  <th className="px-5 py-3">Email</th>
                  <th className="px-5 py-3">Role</th>
                  <th className="px-5 py-3">Credits Balance</th>
                  <th className="px-5 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-100">
                {usersList.map((u) => {
                  const creditVal = editingCredits[u.id] !== undefined ? editingCredits[u.id] : u.credits
                  return (
                    <tr key={u.id} className="hover:bg-zinc-50/50">
                      <td className="px-5 py-3.5 font-bold text-zinc-900">{u.name}</td>
                      <td className="px-5 py-3.5 font-mono text-zinc-600">{u.email}</td>
                      <td className="px-5 py-3.5">
                        <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase ${
                          u.role === 'admin' ? 'bg-orange-100 text-orange-800 border border-orange-200' : 'bg-zinc-100 text-zinc-700'
                        }`}>
                          {u.role}
                        </span>
                      </td>
                      <td className="px-5 py-3.5">
                        <div className="flex items-center gap-2">
                          <input
                            type="number"
                            value={creditVal}
                            onChange={(e) => setEditingCredits({ ...editingCredits, [u.id]: e.target.value })}
                            className="w-28 px-2.5 py-1 rounded-lg border border-zinc-200 bg-zinc-50 font-mono text-xs"
                          />
                          <button
                            type="button"
                            onClick={() => handleUpdateUser(u.id, { credits: Number(creditVal) })}
                            className="px-2.5 py-1 rounded-lg bg-zinc-900 hover:bg-black text-white font-bold text-[11px] cursor-pointer"
                          >
                            Save
                          </button>
                        </div>
                      </td>
                      <td className="px-5 py-3.5 text-right">
                        {u.email !== currentUser?.email && (
                          <button
                            type="button"
                            onClick={() => handleUpdateUser(u.id, { role: u.role === 'admin' ? 'user' : 'admin' })}
                            className="px-2.5 py-1 rounded-lg btn-modern-secondary text-[11px] font-bold cursor-pointer"
                          >
                            {u.role === 'admin' ? 'Demote to User' : 'Make Admin'}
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
      )}

      {/* TAB 3: DEVELOPER API KEYS */}
      {activeTab === 'keys' && (
        <div className="space-y-6">
          <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
            <h3 className="text-xs font-extrabold uppercase tracking-wider text-zinc-800 mb-3">
              Generate New Enterprise API Key
            </h3>
            <form onSubmit={handleCreateKey} className="flex flex-col sm:flex-row items-center gap-3">
              <input
                type="text"
                placeholder="Client / Organization Name (e.g. HDFC Voicebot)"
                value={newKeyName}
                onChange={(e) => setNewKeyName(e.target.value)}
                className="flex-1 w-full px-3.5 py-2 text-xs rounded-xl bg-zinc-50 border border-zinc-200 focus:bg-white focus:outline-none focus:ring-2 focus:ring-orange-600/20"
                required
              />
              <input
                type="number"
                placeholder="Quota (chars)"
                value={newKeyQuota}
                onChange={(e) => setNewKeyQuota(e.target.value)}
                className="w-full sm:w-36 px-3.5 py-2 text-xs rounded-xl bg-zinc-50 border border-zinc-200 focus:bg-white focus:outline-none focus:ring-2 focus:ring-orange-600/20"
                required
              />
              <button
                type="submit"
                className="w-full sm:w-auto px-4 py-2 rounded-xl text-xs font-bold btn-modern-primary flex items-center justify-center gap-1.5 shrink-0 shadow-xs cursor-pointer"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Issue Key</span>
              </button>
            </form>

            {createdKeyToken && (
              <div className="mt-4 p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-xs">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-bold text-emerald-900">Issued Secret Key:</span>
                  <button
                    type="button"
                    onClick={() => copyText(createdKeyToken, 'new_admin_key')}
                    className="px-2.5 py-1 rounded-lg bg-emerald-600 text-white font-bold text-[11px] flex items-center gap-1"
                  >
                    {copiedKey === 'new_admin_key' ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                    <span>{copiedKey === 'new_admin_key' ? 'Copied' : 'Copy'}</span>
                  </button>
                </div>
                <div className="font-mono text-emerald-800 break-all bg-white/80 p-2 rounded border border-emerald-200">
                  {createdKeyToken}
                </div>
              </div>
            )}
          </div>

          <div className="space-y-3">
            {keys.map((k) => (
              <div key={k.id} className="p-4 rounded-2xl bg-white border border-zinc-200 shadow-2xs flex items-center justify-between gap-4">
                <div className="min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="font-bold text-xs text-zinc-900">{k.name}</span>
                    <span className="font-mono text-[11px] text-zinc-500 bg-zinc-100 px-2 py-0.5 rounded">
                      {k.key_prefix || k.key?.slice(0, 16) + '...'}
                    </span>
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                      k.status === 'active' ? 'bg-emerald-100 text-emerald-800' : 'bg-red-100 text-red-800'
                    }`}>
                      {k.status}
                    </span>
                  </div>
                  <div className="text-[11px] text-zinc-500 mt-1 flex gap-3">
                    <span>Used: {Number(k.used || 0).toLocaleString()} chars</span>
                    <span>Quota: {Number(k.quota || 0).toLocaleString()} chars</span>
                    <span>Remaining: {Math.max(0, (k.quota || 0) - (k.used || 0)).toLocaleString()} chars</span>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => copyText(k.key, k.id)}
                    className="px-2.5 py-1.5 rounded-lg bg-zinc-100 hover:bg-zinc-200 text-zinc-700 text-[11px] font-bold flex items-center gap-1 cursor-pointer"
                  >
                    {copiedKey === k.id ? <Check className="w-3 h-3 text-emerald-600" /> : <Copy className="w-3 h-3" />}
                    <span>{copiedKey === k.id ? 'Copied' : 'Copy'}</span>
                  </button>
                  {k.status === 'active' && (
                    <button
                      onClick={() => handleRevokeKey(k.id)}
                      className="p-2 rounded-xl text-zinc-400 hover:text-red-600 hover:bg-red-50 transition cursor-pointer"
                      title="Revoke Key"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 4: TELEMETRY & HARDWARE */}
      {activeTab === 'telemetry' && telemetry && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-500">Accelerator Device</span>
              <div className="text-lg font-black text-zinc-950 mt-1">{telemetry.hardware?.gpu_name}</div>
              <span className="text-xs text-emerald-600 font-bold mt-1 block">
                Mode: {telemetry.hardware?.fp16_mode ? 'FP16 Half Precision' : 'FP32 Precision'}
              </span>
            </div>

            <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-500">Inference Backend</span>
              <div className="text-lg font-black text-orange-600 mt-1">
                {telemetry.hardware?.cuda_available
                  ? `${telemetry.hardware?.vram_used_gb} GB / ${telemetry.hardware?.vram_total_gb} GB`
                  : `${telemetry.stats?.active_voices} Voices Ready`}
              </div>
              <span className="text-xs text-zinc-500 mt-1 block">{telemetry.hardware?.device}</span>
            </div>

            <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-500">Speed Benchmark</span>
              <div className="text-xl font-black text-zinc-950 mt-1">
                {telemetry.stats?.real_time_factor_benchmark}
              </div>
              <span className="text-xs text-zinc-500 mt-1 block">
                Avg Latency: {telemetry.stats?.average_latency_ms} ms
              </span>
            </div>
          </div>

          <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
            <h3 className="text-xs font-extrabold uppercase tracking-wider text-zinc-800 mb-3">
              Platform Aggregated Statistics
            </h3>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
              <div>
                <span className="text-zinc-500 block">Total Inferences:</span>
                <span className="font-bold text-zinc-900 text-sm">{telemetry.stats?.total_requests}</span>
              </div>
              <div>
                <span className="text-zinc-500 block">Total Chars Synthesized:</span>
                <span className="font-bold text-zinc-900 text-sm">{Number(telemetry.stats?.total_characters).toLocaleString()}</span>
              </div>
              <div>
                <span className="text-zinc-500 block">Audio Hours Generated:</span>
                <span className="font-bold text-zinc-900 text-sm">{telemetry.stats?.total_audio_hours} hrs</span>
              </div>
              <div>
                <span className="text-zinc-500 block">Server Uptime:</span>
                <span className="font-bold text-zinc-900 text-sm">{Math.round(telemetry.stats?.uptime_seconds / 60)} mins</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 5: LIVE INFERENCE AUDIT LOGS */}
      {activeTab === 'logs' && (
        <div className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-extrabold uppercase tracking-wider text-zinc-800">
              Live Inference Audit Trail
            </h3>
            <span className="text-xs text-zinc-400">Latest {logs.length} transactions</span>
          </div>

          <div className="divide-y divide-zinc-100 overflow-x-auto">
            {logs.length === 0 ? (
              <div className="py-6 text-center text-xs text-zinc-400">No inference logs recorded yet.</div>
            ) : (
              logs.map((log, i) => (
                <div key={i} className="py-2.5 flex items-center justify-between text-xs gap-4">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-[10px] text-zinc-500 bg-zinc-100 px-1.5 py-0.5 rounded">
                      {log.timestamp || 'now'}
                    </span>
                    <span className="font-bold text-zinc-900">{log.voice || log.speaker || 'diya'}</span>
                    <span className="text-zinc-500">({log.characters ?? log.char_count ?? 0} chars)</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="font-mono text-zinc-600">{log.latency_ms ?? log.latency ?? '310'} ms</span>
                    <span className="font-bold text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                      {log.status || '200 OK'}
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* TAB 6: CONTACT INQUIRIES */}
      {activeTab === 'inquiries' && (
        <div className="space-y-3">
          {inquiries.length === 0 ? (
            <div className="p-8 text-center bg-white border border-zinc-200 rounded-2xl text-xs text-zinc-500">
              No contact inquiries submitted yet.
            </div>
          ) : (
            inquiries.map((inq) => (
              <div key={inq.id} className="p-5 rounded-2xl bg-white border border-zinc-200 shadow-2xs space-y-2">
                <div className="flex items-center justify-between gap-2 flex-wrap">
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-sm text-zinc-950">{inq.name}</span>
                    <span className="text-xs text-zinc-500 font-mono">{inq.email}</span>
                    {inq.company && (
                      <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-orange-50 text-orange-800 border border-orange-200">
                        {inq.company}
                      </span>
                    )}
                  </div>
                  <span className="text-[11px] text-zinc-400">{inq.created_at}</span>
                </div>
                <p className="text-xs text-zinc-700 bg-zinc-50 p-3 rounded-xl border border-zinc-100">{inq.message}</p>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  )
}
