import React, { useState, useRef } from 'react'
import { Volume2, Sparkles, ArrowRight, Play, Pause } from 'lucide-react'
import { VOICES } from '../api.js'

export default function VoicesPage({ selectedVoice, setSelectedVoice, setActivePage }) {
  const [playingId, setPlayingId] = useState(null)
  const audioRef = useRef(null)

  function togglePreview(v, e) {
    if (e) e.stopPropagation()
    if (audioRef.current) {
      audioRef.current.pause()
      audioRef.current = null
    }
    if (playingId === v.id) {
      setPlayingId(null)
      return
    }
    setPlayingId(v.id)
    const audio = new Audio(v.sampleUrl || `/static/samples/sample_${v.id}.wav`)
    audioRef.current = audio
    audio.onended = () => setPlayingId(null)
    audio.onerror = () => setPlayingId(null)
    audio.play().catch(() => setPlayingId(null))
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-14">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between mb-12 gap-4">
        <div>
          <span className="text-xs font-bold uppercase tracking-widest text-orange-600">Voice Catalog</span>
          <h1 className="text-3xl sm:text-4xl font-black text-zinc-950 mt-1.5 tracking-tight">{VOICES.length} Production-Ready Personas</h1>
          <p className="text-zinc-600 text-sm mt-2 max-w-xl">
            Each voice is tuned for a distinct expressive profile, from broadcast authoritative news to warm storytelling and casual conversational customer care.
          </p>
        </div>

        <button
          onClick={() => setActivePage('playground')}
          className="px-5 py-2.5 rounded-xl text-xs font-bold btn-modern-primary flex items-center gap-2 self-start sm:self-auto shadow-sm"
        >
          <span>Open in Voice Studio</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {VOICES.map((v) => (
          <div key={v.id} className="p-6 rounded-3xl bg-white border border-zinc-200/80 shadow-[0_4px_20px_rgb(0,0,0,0.02)] hover:shadow-lg hover:-translate-y-1 transition-all duration-200 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 rounded-2xl bg-orange-50 border border-orange-200/80 flex items-center justify-center text-xl shadow-2xs">
                    {v.gender === 'female' ? '👩' : '👨'}
                  </div>
                  <div>
                    <h3 className="font-bold text-base text-zinc-950">{v.name} ({v.devanagari})</h3>
                    <p className="text-xs text-zinc-500 font-medium">{v.persona}</p>
                  </div>
                </div>
                <span className={`text-[10px] font-bold px-2.5 py-1 rounded-full uppercase tracking-wider ${
                  v.lang === 'hi' 
                    ? 'bg-orange-50 text-orange-700 border border-orange-200' 
                    : v.lang === 'mr'
                    ? 'bg-purple-50 text-purple-700 border border-purple-200'
                    : 'bg-blue-50 text-blue-700 border border-blue-200'
                }`}>
                  {v.langLabel}
                </span>
              </div>

              <p className="text-xs sm:text-sm text-zinc-600 leading-relaxed mb-5 font-normal">
                {v.desc}
              </p>

              <div className="flex flex-wrap gap-1.5 mb-6">
                {v.tags.map((t, idx) => (
                  <span key={idx} className="text-[10px] font-medium px-2.5 py-1 rounded-lg bg-zinc-100 text-zinc-600 border border-zinc-200">
                    {t}
                  </span>
                ))}
              </div>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={(e) => togglePreview(v, e)}
                className="px-3.5 py-2.5 rounded-xl text-xs font-bold bg-orange-50 hover:bg-orange-100 text-orange-700 border border-orange-200 flex items-center gap-1.5 transition shrink-0"
              >
                {playingId === v.id ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5 fill-current" />}
                <span>{playingId === v.id ? 'Stop' : 'Sample'}</span>
              </button>
              <button
                onClick={() => {
                  setSelectedVoice(v.id)
                  setActivePage('playground')
                }}
                className="flex-1 py-2.5 rounded-xl text-xs font-bold btn-modern-secondary flex items-center justify-center gap-2 group"
              >
                <Volume2 className="w-3.5 h-3.5 text-orange-600 group-hover:scale-110 transition-transform" />
                <span>Use in Studio</span>
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
