import React, { useState, useEffect } from 'react'
import { X, Sparkles, Check, Send, Zap, Building2, HelpCircle } from 'lucide-react'

export default function TopupModal({ isOpen, onClose, onTopupSuccess, currentUser }) {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [useCase, setUseCase] = useState('Telephony Voicebot & IVR')
  const [requestedChars, setRequestedChars] = useState(50000)
  const [isOther, setIsOther] = useState(false)
  const [customChars, setCustomChars] = useState('')
  const [note, setNote] = useState('')
  const [loading, setLoading] = useState(false)
  const [successData, setSuccessData] = useState(null)
  const [errorMsg, setErrorMsg] = useState(null)

  // Prefill details if user is logged in
  useEffect(() => {
    if (currentUser) {
      if (currentUser.name) setName(currentUser.name)
      if (currentUser.email) setEmail(currentUser.email)
    }
  }, [currentUser, isOpen])

  if (!isOpen) return null

  const quotaTiers = [
    { chars: 25000, label: '25,000 chars', desc: 'Starter Testing' },
    { chars: 50000, label: '50,000 chars', desc: 'Standard App Trial' },
    { chars: 100000, label: '100,000 chars', desc: 'Developer Integration' },
    { chars: 500000, label: '500,000 chars', desc: 'Production Voicebot' }
  ]

  const useCases = [
    'Telephony Voicebot & IVR',
    'AI Outbound Agent / Call Center',
    'YouTube & Audio Content Creation',
    'E-Learning & Educational Videos',
    'Mobile / Web App Integration',
    'Enterprise Research & Evaluation',
    'Other / Custom Project'
  ]

  async function handleSubmit(e) {
    e.preventDefault()
    if (!name.trim() || !email.trim()) {
      setErrorMsg('Please provide your name and email.')
      return
    }

    const finalChars = isOther ? Number(customChars) : Number(requestedChars)
    if (!finalChars || isNaN(finalChars) || finalChars <= 0) {
      setErrorMsg('Please specify a valid character / credit amount (minimum 1,000).')
      return
    }

    setLoading(true)
    setErrorMsg(null)

    try {
      const res = await fetch('/v1/quota/request', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: name.trim(),
          email: email.trim(),
          use_case: useCase,
          requested_chars: finalChars,
          note: note.trim()
        })
      })

      if (res.ok) {
        const data = await res.json()
        setSuccessData(data)
        setTimeout(() => {
          onClose()
          setSuccessData(null)
        }, 3000)
      } else {
        const err = await res.json()
        setErrorMsg(err.detail || 'Unable to submit request. Please try again.')
      }
    } catch (err) {
      setErrorMsg('Network error. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40 backdrop-blur-xs animate-in fade-in duration-150">
      <div className="w-full max-w-lg bg-white rounded-2xl border border-zinc-200 shadow-2xl overflow-hidden p-6 relative">
        
        {/* Close Button */}
        <button
          type="button"
          onClick={onClose}
          className="absolute top-4 right-4 p-1.5 rounded-lg text-zinc-400 hover:text-zinc-700 hover:bg-zinc-100 transition"
        >
          <X className="w-4 h-4" />
        </button>

        {/* Modal Header */}
        <div className="flex items-center gap-2 mb-1">
          <div className="w-8 h-8 rounded-xl bg-orange-100 border border-orange-200 flex items-center justify-center text-orange-600 font-bold shadow-2xs">
            <Zap className="w-4 h-4 fill-orange-600" />
          </div>
          <div>
            <span className="text-[10px] font-extrabold uppercase tracking-wider text-orange-700 bg-orange-50 px-2 py-0.5 rounded-full border border-orange-200/80">
              Public Beta Program
            </span>
            <h3 className="font-extrabold text-base text-zinc-950 mt-0.5">
              Request Additional Character Quota
            </h3>
          </div>
        </div>

        <p className="text-xs text-zinc-600 mb-5 leading-relaxed">
          Need extra capacity for testing, an AI voice agent, or an app integration? Apply below for complimentary beta quota allocation.
        </p>

        {/* Success View */}
        {successData ? (
          <div className="p-6 rounded-2xl bg-emerald-50/80 border border-emerald-200 text-center animate-in zoom-in-95 duration-200">
            <div className="w-12 h-12 rounded-full bg-emerald-100 text-emerald-600 mx-auto flex items-center justify-center mb-3">
              <Check className="w-6 h-6 stroke-[3]" />
            </div>
            <h4 className="font-bold text-sm text-emerald-950">Application Submitted!</h4>
            <p className="text-xs text-emerald-700 mt-1 max-w-sm mx-auto">
              Your quota application has been received and is pending administrator review. Credits will be added to your account once approved.
            </p>
            <div className="mt-3 inline-block px-3 py-1 rounded-full bg-white text-[11px] font-mono font-bold text-emerald-800 border border-emerald-200 shadow-2xs">
              ID: {successData.request_id}
            </div>
          </div>
        ) : (
          /* Application Form */
          <form onSubmit={handleSubmit} className="space-y-4">
            
            {errorMsg && (
              <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-red-700 font-semibold">
                {errorMsg}
              </div>
            )}

            {/* Name & Email inputs */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-[11px] font-bold text-zinc-700 uppercase tracking-wider mb-1">
                  Your Name
                </label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Arjav Badjate"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-xl bg-zinc-50 border border-zinc-200 focus:bg-white focus:outline-none focus:ring-2 focus:ring-orange-600/20 focus:border-orange-600 transition"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-zinc-700 uppercase tracking-wider mb-1">
                  Work / Personal Email
                </label>
                <input
                  type="email"
                  required
                  placeholder="name@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-xl bg-zinc-50 border border-zinc-200 focus:bg-white focus:outline-none focus:ring-2 focus:ring-orange-600/20 focus:border-orange-600 transition"
                />
              </div>
            </div>

            {/* Use Case Dropdown */}
            <div>
              <label className="block text-[11px] font-bold text-zinc-700 uppercase tracking-wider mb-1">
                Primary Use Case
              </label>
              <select
                value={useCase}
                onChange={(e) => setUseCase(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-xl bg-zinc-50 border border-zinc-200 focus:bg-white focus:outline-none focus:ring-2 focus:ring-orange-600/20 focus:border-orange-600 transition cursor-pointer"
              >
                {useCases.map((u) => (
                  <option key={u} value={u}>{u}</option>
                ))}
              </select>
            </div>

            {/* Quota Selection Pills */}
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="block text-[11px] font-bold text-zinc-700 uppercase tracking-wider">
                  Requested Character Allowance
                </label>
                <span className="text-[10px] text-zinc-400 font-semibold">
                  {isOther ? `${Number(customChars || 0).toLocaleString()} chars` : `${requestedChars.toLocaleString()} chars`}
                </span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                {quotaTiers.map((tier) => {
                  const isSelected = !isOther && requestedChars === tier.chars
                  return (
                    <button
                      key={tier.chars}
                      type="button"
                      onClick={() => {
                        setIsOther(false)
                        setRequestedChars(tier.chars)
                      }}
                      className={`p-2.5 rounded-xl border text-left transition-all ${
                        isSelected
                          ? 'bg-orange-50/80 border-orange-500 shadow-2xs ring-1 ring-orange-500/20'
                          : 'bg-zinc-50/60 hover:bg-zinc-100 border-zinc-200'
                      }`}
                    >
                      <span className="block text-xs font-black text-zinc-950">{tier.label}</span>
                      <span className="text-[10px] text-zinc-500 font-medium">{tier.desc}</span>
                    </button>
                  )
                })}

                {/* Other / Custom Tier Button */}
                <button
                  type="button"
                  onClick={() => setIsOther(true)}
                  className={`p-2.5 rounded-xl border text-left transition-all col-span-2 sm:col-span-1 ${
                    isOther
                      ? 'bg-orange-50/80 border-orange-500 shadow-2xs ring-1 ring-orange-500/20'
                      : 'bg-zinc-50/60 hover:bg-zinc-100 border-zinc-200'
                  }`}
                >
                  <span className="block text-xs font-black text-zinc-950">Other / Custom</span>
                  <span className="text-[10px] text-zinc-500 font-medium">Specify your amount</span>
                </button>
              </div>

              {/* Custom Input Field when "Other" is selected */}
              {isOther && (
                <div className="mt-2.5 p-3 rounded-xl bg-orange-50/50 border border-orange-200/80 animate-in fade-in duration-150">
                  <label className="block text-[10px] font-extrabold text-orange-900 uppercase tracking-wider mb-1">
                    Enter Exact Characters / Credits Required:
                  </label>
                  <div className="relative">
                    <input
                      type="number"
                      min="1000"
                      max="10000000"
                      step="1000"
                      required
                      placeholder="e.g. 75000"
                      value={customChars}
                      onChange={(e) => setCustomChars(e.target.value)}
                      className="w-full pl-3 pr-16 py-2 text-xs font-bold rounded-lg bg-white border border-orange-300 focus:outline-none focus:ring-2 focus:ring-orange-600/30 text-zinc-900"
                    />
                    <span className="absolute right-3 top-1/2 -translate-y-1/2 text-[10px] font-extrabold text-orange-700 uppercase">
                      chars
                    </span>
                  </div>
                  {customChars && Number(customChars) > 0 && (
                    <span className="text-[10px] text-orange-700/80 font-medium mt-1 block">
                      ≈ {Math.round(Number(customChars) / 750)} mins of studio speech (at ~12.5 chars/sec)
                    </span>
                  )}
                </div>
              )}
            </div>

            {/* Project Note */}
            <div>
              <label className="block text-[11px] font-bold text-zinc-700 uppercase tracking-wider mb-1">
                Project Note / Integration Details <span className="text-zinc-400 font-normal lowercase">(optional)</span>
              </label>
              <textarea
                rows={2}
                placeholder="Briefly describe your application or integration requirements..."
                value={note}
                onChange={(e) => setNote(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-xl bg-zinc-50 border border-zinc-200 focus:bg-white focus:outline-none focus:ring-2 focus:ring-orange-600/20 focus:border-orange-600 transition resize-none"
              />
            </div>

            {/* Submit Button */}
            <div className="pt-2">
              <button
                type="submit"
                disabled={loading}
                className="w-full py-2.5 rounded-xl font-bold text-xs btn-modern-primary flex items-center justify-center gap-2 shadow-xs disabled:opacity-50"
              >
                {loading ? (
                  <span>Submitting Application...</span>
                ) : (
                  <>
                    <Send className="w-3.5 h-3.5" />
                    <span>Submit Quota Request</span>
                  </>
                )}
              </button>
              <p className="text-[10px] text-center text-zinc-400 mt-2">
                Instant starter quota automatically added to eligible accounts on submission.
              </p>
            </div>

          </form>
        )}

      </div>
    </div>
  )
}
