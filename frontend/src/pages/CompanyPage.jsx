import React, { useState } from 'react'
import { Building2, Mail, MapPin, Send, CheckCircle2 } from 'lucide-react'

export default function CompanyPage() {
  const [submitted, setSubmitted] = useState(false)
  const [loading, setLoading] = useState(false)
  const [errorMsg, setErrorMsg] = useState(null)
  const [formData, setFormData] = useState({ name: '', email: '', company: '', message: '' })

  async function handleSubmit(e) {
    e.preventDefault()
    setLoading(true)
    setErrorMsg(null)
    try {
      const res = await fetch('/v1/contact', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      })
      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(err.detail || 'Failed to send inquiry.')
      }
      setSubmitted(true)
    } catch (err) {
      setErrorMsg(err.message || 'Network error sending inquiry.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-12">
      <div className="max-w-3xl mb-12">
        <span className="text-xs font-bold uppercase tracking-wider text-amber-600">About Parshv AI</span>
        <h1 className="text-3xl font-extrabold text-zinc-950 mt-1">Our Mission: Voice AI for Every Indian</h1>
        <p className="text-zinc-600 text-sm mt-3 leading-relaxed">
          Parshv AI is an Indian deep-tech speech intelligence platform. We are dedicated to creating high-fidelity, emotionally expressive speech models for Indian languages that eliminate robotic inflections and mispronounced words.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Contact info (5 cols) */}
        <div className="lg:col-span-5 flex flex-col gap-6">
          <div className="p-6 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
            <h2 className="font-bold text-base text-zinc-900 mb-4">Headquarters</h2>
            <div className="space-y-4 text-xs text-zinc-600">
              <div className="flex items-start gap-3">
                <MapPin className="w-4 h-4 text-amber-600 flex-shrink-0 mt-0.5" />
                <span>India Innovation Hub, Mumbai & Bengaluru, India</span>
              </div>
              <div className="flex items-center gap-3">
                <Mail className="w-4 h-4 text-amber-600 flex-shrink-0" />
                <span>contact@parshv.ai / enterprise@parshv.ai</span>
              </div>
            </div>
          </div>

          <div className="p-6 rounded-2xl bg-amber-50/50 border border-amber-200">
            <h3 className="font-bold text-sm text-amber-900 mb-2">Enterprise Custom Deployments</h3>
            <p className="text-xs text-amber-800 leading-relaxed">
              We work directly with Indian banks, healthcare organizations, and high-volume BPOs to deploy custom private voice models on sovereign on-premise infrastructure.
            </p>
          </div>
        </div>

        {/* Contact Form (7 cols) */}
        <div className="lg:col-span-7">
          <div className="p-6 sm:p-8 rounded-2xl bg-white border border-zinc-200 shadow-2xs">
            <h2 className="font-bold text-base text-zinc-900 mb-1">Get in Touch with our AI Team</h2>
            <p className="text-xs text-zinc-500 mb-6">Inquire for custom voice cloning, enterprise volume pricing, or partnerships.</p>

            {submitted ? (
              <div className="p-6 rounded-xl bg-emerald-50 border border-emerald-200 text-center">
                <CheckCircle2 className="w-10 h-10 text-emerald-600 mx-auto mb-2" />
                <h4 className="font-bold text-sm text-emerald-950">Thank You for Reaching Out!</h4>
                <p className="text-xs text-emerald-800 mt-1">Our speech intelligence engineer will contact you within 24 hours.</p>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-4">
                {errorMsg && (
                  <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-xs text-red-700 font-semibold">
                    {errorMsg}
                  </div>
                )}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-bold text-zinc-700 mb-1">Your Name</label>
                    <input
                      type="text"
                      required
                      placeholder="e.g. Rahul Sharma"
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      className="w-full px-3 py-2 text-xs bg-zinc-50 border border-zinc-300 rounded-lg text-zinc-900 focus:outline-none focus:border-amber-600"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-bold text-zinc-700 mb-1">Work Email</label>
                    <input
                      type="email"
                      required
                      placeholder="rahul@company.com"
                      value={formData.email}
                      onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                      className="w-full px-3 py-2 text-xs bg-zinc-50 border border-zinc-300 rounded-lg text-zinc-900 focus:outline-none focus:border-amber-600"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-bold text-zinc-700 mb-1">Company / Organization</label>
                  <input
                    type="text"
                    placeholder="e.g. Swiggy, HDFC, or Startup Name"
                    value={formData.company}
                    onChange={(e) => setFormData({ ...formData, company: e.target.value })}
                    className="w-full px-3 py-2 text-xs bg-zinc-50 border border-zinc-300 rounded-lg text-zinc-900 focus:outline-none focus:border-amber-600"
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold text-zinc-700 mb-1">How can we help?</label>
                  <textarea
                    rows={4}
                    required
                    placeholder="Tell us about your audio volume, language requirements, or deployment needs..."
                    value={formData.message}
                    onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                    className="w-full px-3 py-2 text-xs bg-zinc-50 border border-zinc-300 rounded-lg text-zinc-900 focus:outline-none focus:border-amber-600 resize-none"
                  />
                </div>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full py-3 rounded-xl font-bold text-xs bg-amber-600 hover:bg-amber-700 text-white shadow-sm transition active:scale-95 flex items-center justify-center gap-2 disabled:opacity-50"
                >
                  <Send className="w-3.5 h-3.5" />
                  <span>{loading ? 'Sending...' : 'Send Inquiry'}</span>
                </button>
              </form>
            )}
          </div>
        </div>

      </div>
    </div>
  )
}
