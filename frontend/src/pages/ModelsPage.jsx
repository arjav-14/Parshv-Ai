import React from 'react'
import { Zap, Volume2, PiggyBank, ShieldCheck, Check, ArrowRight, Sparkles, Globe, Cpu } from 'lucide-react'

export default function ModelsPage({ setActivePage }) {
  const advantages = [
    {
      icon: <Zap className="w-6 h-6 text-orange-600" />,
      title: 'Ultra-Low Latency (<120ms TTFA)',
      badge: 'Speed Benchmark',
      headline: 'Real-time enough for live conversations',
      desc: 'With a 23× real-time factor, Parshv streams audio chunks within 120 milliseconds. Your users hear instant, responsive answers with zero awkward waiting pauses.',
      stat: '23.2×',
      statLabel: 'Faster Than Real-Time'
    },
    {
      icon: <Volume2 className="w-6 h-6 text-orange-600" />,
      title: '24 kHz Studio Broadcast Clarity',
      badge: 'Audio Quality',
      headline: 'Broadcast studio sound, not telephone audio',
      desc: 'Most traditional speech models downsample to 16 kHz or 8 kHz telephone quality. Parshv outputs full 24,000 Hz studio audio with natural human breathing and clear acoustics.',
      stat: '24 kHz',
      statLabel: 'Studio HD Sample Rate'
    },
    {
      icon: <PiggyBank className="w-6 h-6 text-orange-600" />,
      title: '10× Lower Infrastructure Costs',
      badge: 'Cost Efficiency',
      headline: 'Run on standard hardware without giant GPU bills',
      desc: 'Heavy 7-Billion parameter models cost thousands of dollars a month to host. Parshv is optimized into a lightweight 315 MB footprint that serves high concurrency on standard servers.',
      stat: '10×',
      statLabel: 'Lower Hosting Costs'
    },
    {
      icon: <Globe className="w-6 h-6 text-orange-600" />,
      title: 'Authentic Indian Text Normalization',
      badge: 'Indic Native',
      headline: 'Correct pronunciation of amounts, dates & names',
      desc: 'Global TTS engines slaughter Indian numbers and accents. Parshv has a built-in verbalizer that speaks ₹ (Rupees), Crores, Lakhs, phone numbers, and Devanagari conjuncts natively.',
      stat: '100%',
      statLabel: 'Native Number Expansion'
    }
  ]

  const comparison = [
    { metric: 'Audio Quality', parshv: '24 kHz Studio HD', legacy: '16 kHz (Robotic/muffled)', llm: '24 kHz (Heavy compute)' },
    { metric: 'Inference Latency', parshv: '< 120 ms (Instant)', legacy: '400 ms - 800 ms', llm: '1,500 ms - 3,000 ms' },
    { metric: 'Indian Number Verbalizer', parshv: 'Native Crores, Lakhs, ₹', legacy: 'Slurred / English numbers', llm: 'Variable / Unreliable' },
    { metric: 'Memory / VRAM Footprint', parshv: '~1.2 GB VRAM (Lightweight)', legacy: '2.5 GB - 4 GB', llm: '16 GB - 40 GB (Expensive)' },
    { metric: 'Enterprise Security & Auth', parshv: 'Strict Role-Based Access Control', legacy: 'Basic / Shared Keys', llm: 'Third-Party Cloud Gateways' },
  ]

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-14">
      
      {/* Page Header */}
      <div className="max-w-3xl mb-14">
        <span className="text-xs font-bold uppercase tracking-widest text-orange-600">Engine Advantages</span>
        <h1 className="text-3xl sm:text-4xl font-black text-zinc-950 mt-1.5 tracking-tight">
          Why Parshv Leads in Voice Performance
        </h1>
        <p className="text-zinc-600 text-sm sm:text-base mt-2 leading-relaxed">
          Built from the ground up for Indian speech — delivering broadcast studio quality, ultra-low latency, and 10x lower compute costs than bloated global models.
        </p>
      </div>

      {/* 4 Core Advantages Bento Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-16">
        {advantages.map((adv, idx) => (
          <div 
            key={idx} 
            className="p-7 rounded-3xl bg-white border border-zinc-200/80 shadow-[0_4px_20px_rgb(0,0,0,0.02)] hover:shadow-lg hover:-translate-y-1 transition-all duration-200 flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between mb-5">
                <div className="w-12 h-12 rounded-2xl bg-orange-50 border border-orange-200/80 flex items-center justify-center shadow-2xs">
                  {adv.icon}
                </div>
                <span className="text-xs font-bold px-3 py-1 rounded-full bg-orange-100 text-orange-800 border border-orange-200 shadow-2xs">
                  {adv.badge}
                </span>
              </div>

              <h2 className="text-xl font-bold text-zinc-950 mb-1">{adv.title}</h2>
              <p className="text-xs font-semibold text-orange-700 mb-3">{adv.headline}</p>
              <p className="text-xs sm:text-sm text-zinc-600 leading-relaxed font-normal">{adv.desc}</p>
            </div>

            <div className="mt-8 pt-5 border-t border-zinc-100 flex items-center justify-between">
              <div>
                <span className="text-2xl font-black text-zinc-950">{adv.stat}</span>
                <span className="text-[11px] font-bold text-zinc-500 uppercase tracking-wider block mt-0.5">{adv.statLabel}</span>
              </div>
              <button
                type="button"
                onClick={() => setActivePage && setActivePage('playground')}
                className="text-xs font-bold text-orange-600 hover:text-orange-700 inline-flex items-center gap-1 group"
              >
                <span>Hear in Studio</span>
                <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Industry Comparison Table */}
      <div className="bg-white rounded-3xl border border-zinc-200/80 shadow-[0_4px_25px_rgb(0,0,0,0.03)] overflow-hidden mb-12">
        <div className="px-6 py-5 border-b border-zinc-200 bg-gradient-to-r from-orange-50/50 via-white to-white flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h2 className="font-extrabold text-base text-zinc-950">Architecture Benchmark Comparison</h2>
            <p className="text-xs text-zinc-500 mt-0.5">How Parshv compares to legacy cloud APIs and heavy 7B-parameter voice models.</p>
          </div>
          <span className="text-xs font-bold px-3 py-1 rounded-full bg-orange-600 text-white shadow-2xs self-start sm:self-auto">
            Parshv Verified
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-zinc-50 text-zinc-500 border-b border-zinc-200 font-bold uppercase tracking-wider text-[10px]">
              <tr>
                <th className="px-6 py-3.5">Capability / Metric</th>
                <th className="px-6 py-3.5 text-orange-700 font-extrabold bg-orange-50/60">Parshv AI</th>
                <th className="px-6 py-3.5">Traditional Cloud TTS</th>
                <th className="px-6 py-3.5">Heavy 7B Speech Models</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-zinc-100 font-medium">
              {comparison.map((row, rIdx) => (
                <tr key={rIdx} className="hover:bg-zinc-50/60 transition-colors">
                  <td className="px-6 py-4 font-bold text-zinc-950">{row.metric}</td>
                  <td className="px-6 py-4 text-orange-800 font-bold bg-orange-50/40">
                    <span className="inline-flex items-center gap-1.5">
                      <Check className="w-4 h-4 text-orange-600 stroke-[2.5]" />
                      {row.parshv}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-zinc-600">{row.legacy}</td>
                  <td className="px-6 py-4 text-zinc-600">{row.llm}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  )
}
