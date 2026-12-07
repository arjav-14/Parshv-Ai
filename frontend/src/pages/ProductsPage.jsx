import React from 'react'
import { Volume2, Radio, ArrowRight } from 'lucide-react'
import { VOICES } from '../api.js'

export default function ProductsPage({ setActivePage }) {
  const products = [
    {
      icon: <Volume2 className="w-6 h-6 text-orange-600" />,
      title: 'Parshv-TTS (Speech Synthesis)',
      badge: 'Active Production',
      desc: `High-speed 24 kHz neural text-to-speech for Hindi, Marathi, and English. Generates complete studio-grade WAV audio across ${VOICES.length} verified personas with emotion modulation.`,
      features: [
        '24 kHz Studio Audio Output',
        `${VOICES.length} Curated Indian Voice Personas`,
        'Devanagari Anusvara & Nukta Normalizer',
        'Standard REST & Low-Latency Streaming APIs'
      ],
      action: 'Try in Voice Studio',
      target: 'playground'
    },
    {
      icon: <Radio className="w-6 h-6 text-orange-600" />,
      title: 'Parshv Real-Time Streaming API',
      badge: 'Low-Latency',
      desc: 'Streams raw 24 kHz 16-bit PCM audio chunks in real time as they are synthesized. Ideal for responsive applications, live audio players, and low-latency pipelines.',
      features: [
        'Chunked PCM Audio Delivery',
        'Sub-120ms Time-to-First-Audio (TTFA)',
        'Direct /v1/tts/stream Endpoint',
        'High Concurrency & Fast RTF'
      ],
      action: 'View Streaming Guide',
      target: 'docs'
    }
  ]

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-14">
      <div className="max-w-3xl mb-12">
        <span className="text-xs font-bold uppercase tracking-widest text-orange-600">Product Lineup</span>
        <h1 className="text-3xl sm:text-4xl font-black text-zinc-950 mt-1.5 tracking-tight">Production Speech Products</h1>
        <p className="text-zinc-600 text-sm mt-2">
          Production-verified speech synthesis products running live on the Parshv neural engine.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-5xl">
        {products.map((p, idx) => (
          <div key={idx} className="p-7 rounded-3xl bg-white border border-zinc-200/80 shadow-[0_4px_20px_rgb(0,0,0,0.02)] hover:shadow-lg hover:-translate-y-1 transition-all duration-200 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between mb-5">
                <div className="w-12 h-12 rounded-2xl bg-orange-50 border border-orange-200/80 flex items-center justify-center shadow-2xs">
                  {p.icon}
                </div>
                <span className="text-xs font-bold px-3 py-1 rounded-full bg-zinc-100 text-zinc-700 border border-zinc-200/80 shadow-2xs">
                  {p.badge}
                </span>
              </div>
              <h2 className="text-xl font-bold text-zinc-950 mb-2">{p.title}</h2>
              <p className="text-xs sm:text-sm text-zinc-600 leading-relaxed mb-5 font-normal">{p.desc}</p>
              
              <ul className="space-y-2 mb-8">
                {p.features.map((f, fIdx) => (
                  <li key={fIdx} className="text-xs text-zinc-700 flex items-center gap-2.5">
                    <span className="w-1.5 h-1.5 rounded-full bg-orange-600"></span>
                    <span className="font-medium">{f}</span>
                  </li>
                ))}
              </ul>
            </div>

            <button
              onClick={() => setActivePage(p.target)}
              className="w-full py-2.5 rounded-xl text-xs font-bold btn-modern-secondary flex items-center justify-center gap-1.5"
            >
              <span>{p.action}</span>
              <ArrowRight className="w-3.5 h-3.5 text-zinc-500" />
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}
