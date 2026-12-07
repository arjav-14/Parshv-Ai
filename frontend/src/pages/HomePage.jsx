import React from 'react'
import { Sparkles, ArrowRight, Zap, Volume2, Shield, Globe, Award, Layers, ArrowUpRight, CheckCircle2 } from 'lucide-react'

export default function HomePage({ setActivePage, setSelectedVoice }) {
  return (
    <div className="flex flex-col">
      
      {/* Modern Hero Section */}
      <section className="relative pt-20 pb-24 px-4 sm:px-6 bg-dot-grid border-b border-zinc-200/80 overflow-hidden">
        
        {/* Soft radial aura */}
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-gradient-to-b from-orange-400/15 via-amber-300/10 to-transparent blur-3xl pointer-events-none rounded-full" />

        <div className="max-w-5xl mx-auto text-center relative z-10">
          
          {/* Shimmer Badge */}
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-bold text-orange-900 bg-white border border-orange-200 shadow-xs mb-8">
            <span className="text-sm">🇮🇳</span>
            <span className="font-semibold">Built for India · Native Hindi, Marathi & English</span>
          </div>

          {/* Headline */}
          <h1 className="text-4xl sm:text-6xl md:text-7xl font-black text-zinc-950 tracking-tight leading-[1.1] mb-6">
            Intelligence that speaks <br />
            <span className="bg-gradient-to-r from-orange-600 via-amber-600 to-orange-700 bg-clip-text text-transparent">
              India's authentic voice.
            </span>
          </h1>

          <p className="text-base sm:text-xl text-zinc-600 max-w-2xl mx-auto leading-relaxed font-normal mb-10">
            Enterprise 24 kHz neural speech synthesis with expressive emotion control, native Devanagari verbalization, and sub-120 ms latency.
          </p>

          {/* Modern Action Buttons */}
          <div className="flex flex-wrap items-center justify-center gap-3.5">
            <button
              onClick={() => setActivePage('playground')}
              className="px-6 py-3 rounded-xl font-bold text-sm btn-modern-primary flex items-center gap-2 shadow-md shadow-orange-600/20 active:scale-95 transition-all"
            >
              <span>Get started free</span>
              <ArrowRight className="w-4 h-4" />
            </button>
            <button
              onClick={() => setActivePage('products')}
              className="px-6 py-3 rounded-xl font-semibold text-sm btn-modern-secondary flex items-center gap-1.5 shadow-2xs"
            >
              <span>Explore products</span>
              <ArrowUpRight className="w-4 h-4 text-zinc-500" />
            </button>
          </div>

        </div>
      </section>

      {/* Modern Bento Feature Grid */}
      <section className="py-20 px-4 sm:px-6 bg-[#FAFAF9]">
        <div className="max-w-7xl mx-auto">
          <div className="text-center max-w-2xl mx-auto mb-14">
            <span className="text-xs font-bold uppercase tracking-widest text-orange-600">Core Advantages</span>
            <h2 className="text-3xl sm:text-4xl font-black text-zinc-950 mt-1.5 tracking-tight">
              Engineered for Indian Speech
            </h2>
            <p className="text-zinc-600 text-sm mt-2">
              Unlike global models, Parshv is built specifically for Indian phonetics, cadence, and numbers.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            
            <div 
              onClick={() => setActivePage('voices')}
              className="p-7 rounded-3xl bg-white border border-zinc-200/80 shadow-[0_4px_20px_rgb(0,0,0,0.03)] hover:shadow-lg hover:-translate-y-1 transition-all duration-200 flex flex-col justify-between cursor-pointer"
            >
              <div>
                <div className="w-12 h-12 rounded-2xl bg-orange-50 border border-orange-200 flex items-center justify-center text-orange-600 mb-5 shadow-2xs">
                  <Globe className="w-6 h-6" />
                </div>
                <h3 className="font-bold text-lg text-zinc-950 mb-2">Native Indic Multilingual</h3>
                <p className="text-xs sm:text-sm text-zinc-600 leading-relaxed font-normal">
                  End-to-end trained on native Hindi, Marathi, and Indian English speech. Accurately renders code-switching, retroflex stops, and regional cadence.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-zinc-100 flex items-center gap-2 text-xs font-bold text-orange-600">
                <span>Explore Hindi & Marathi Voices</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </div>
            </div>

            <div 
              onClick={() => setActivePage('docs')}
              className="p-7 rounded-3xl bg-white border border-zinc-200/80 shadow-[0_4px_20px_rgb(0,0,0,0.03)] hover:shadow-lg hover:-translate-y-1 transition-all duration-200 flex flex-col justify-between cursor-pointer"
            >
              <div>
                <div className="w-12 h-12 rounded-2xl bg-orange-50 border border-orange-200 flex items-center justify-center text-orange-600 mb-5 shadow-2xs">
                  <Zap className="w-6 h-6" />
                </div>
                <h3 className="font-bold text-lg text-zinc-950 mb-2">Sub-120ms Latency Streaming</h3>
                <p className="text-xs sm:text-sm text-zinc-600 leading-relaxed font-normal">
                  Streams 24 kHz 16-bit PCM chunks as they generate. Built for high-concurrency telephony voicebots, AI outbound sales, and IVR routing.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-zinc-100 flex items-center gap-2 text-xs font-bold text-orange-600">
                <span>View Streaming API Specs</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </div>
            </div>

            <div 
              onClick={() => setActivePage('models')}
              className="p-7 rounded-3xl bg-white border border-zinc-200/80 shadow-[0_4px_20px_rgb(0,0,0,0.03)] hover:shadow-lg hover:-translate-y-1 transition-all duration-200 flex flex-col justify-between cursor-pointer"
            >
              <div>
                <div className="w-12 h-12 rounded-2xl bg-orange-50 border border-orange-200 flex items-center justify-center text-orange-600 mb-5 shadow-2xs">
                  <Sparkles className="w-6 h-6" />
                </div>
                <h3 className="font-bold text-lg text-zinc-950 mb-2">Smart Verbalizer & Normalizer</h3>
                <p className="text-xs sm:text-sm text-zinc-600 leading-relaxed font-normal">
                  Correctly pronounces Indian numbers, amounts (₹, Crores, Lakhs), dates, Devanagari anusvara, and nukta without slurred consonants.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-zinc-100 flex items-center gap-2 text-xs font-bold text-orange-600">
                <span>See Architecture & Benchmarks</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </div>
            </div>

          </div>
        </div>
      </section>

    </div>
  )
}
