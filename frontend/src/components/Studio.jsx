import React, { useState, useEffect, useRef } from 'react'
import { 
  Sparkles, Loader2, Volume2, Play, Pause, Download, 
  ChevronDown, Check, Globe, Sliders, RefreshCw, Layers,
  Mic, ArrowRight, X, ExternalLink
} from 'lucide-react'
import { VOICES, SAMPLES, EMOTIONS, synthesizeSpeech, synthesizeSpeechStream } from '../api.js'
import AudioPlayer from './AudioPlayer.jsx'

export default function Studio({ selectedVoice, setSelectedVoice, onOpenVoicesPage, currentUser, onOpenAuth, onCreditsUpdate, onOpenTopup }) {
  const [activeMode, setActiveMode] = useState('tts') // 'tts' | 'cloning' | 'conversion'
  const [language, setLanguage] = useState('hi')
  const [emotion, setEmotion] = useState('')
  const [speed, setSpeed] = useState(1.0)
  const [text, setText] = useState(SAMPLES.hi)
  const [loading, setLoading] = useState(false)
  const [streamingActive, setStreamingActive] = useState(false)
  const [ttfaMs, setTtfaMs] = useState(null)
  const [error, setError] = useState(null)
  const [audioResult, setAudioResult] = useState(null)
  const [isVoicePickerOpen, setIsVoicePickerOpen] = useState(false)
  const [previewingVoiceId, setPreviewingVoiceId] = useState(null)
  
  const previewAudioRef = useRef(null)
  const audioOutputRef = useRef(null)

  // Voice lookup (defaults to Diya)
  const activeVoice = VOICES.find(v => v.id === selectedVoice) || VOICES[0]

  // Auto-adapt language based on text script (Devanagari vs Latin)
  function handleTextChange(val) {
    setText(val)
    const hasDevanagari = /[\u0900-\u097F]/.test(val)
    const hasLatin = /[a-zA-Z]/.test(val)
    if (hasDevanagari) {
      if (val.includes('\u0933')) {
        setLanguage('mr')
      } else if (language === 'en' || !language) {
        setLanguage('hi')
      }
    } else if (hasLatin && !hasDevanagari && (language === 'hi' || language === 'mr')) {
      setLanguage('en')
    }
  }

  // Sync language and sample text when selecting a voice
  function handleSelectVoice(voiceId) {
    setSelectedVoice(voiceId)
    const v = VOICES.find(x => x.id === voiceId)
    if (v) {
      const hasDevanagari = /[\u0900-\u097F]/.test(text)
      const hasLatin = /[a-zA-Z]/.test(text)
      if (text === SAMPLES.hi || text === SAMPLES.mr || text === SAMPLES.en || !text.trim()) {
        if (v.lang === 'en') {
          setLanguage('en')
          setText(SAMPLES.en)
        } else if (v.lang === 'mr') {
          setLanguage('mr')
          setText(SAMPLES.mr)
        } else {
          setLanguage('hi')
          setText(SAMPLES.hi)
        }
      } else {
        // Custom user text: lock language to script to prevent static/noise
        if (hasDevanagari) {
          setLanguage(text.includes('\u0933') ? 'mr' : 'hi')
        } else if (hasLatin && !hasDevanagari) {
          setLanguage('en')
        }
      }
    }
    setIsVoicePickerOpen(false)
  }

  // Examples from the design
  const examples = [
    {
      title: 'Welcome to our platform!',
      text: 'नमस्ते! पारश्व एआई में आपका स्वागत है। उच्च गुणवत्ता वाली 24 kHz आवाज़ का अनुभव करें।',
      voice: 'diya',
      lang: 'hi'
    },
    {
      title: 'The future is here.',
      text: "The future of Indian voice synthesis is here. Instantaneous, expressive, and studio-grade.",
      voice: 'tara',
      lang: 'en'
    },
    {
      title: 'Build. Create. Innovate.',
      text: 'आपल्या व्यवसायासाठी अतिशय वास्तववादी आणि नैसर्गिक 24 kHz मराठी व्हॉईस तयार करा.',
      voice: 'siya',
      lang: 'mr'
    },
    {
      title: 'Hindi Story (Meera)',
      text: 'एक छोटे से गाँव में, एक नन्हीं चिड़िया रोज़ सुबह सूरज से पहले उठकर सबको जगाती थी।',
      voice: 'meera',
      lang: 'hi'
    }
  ]

  // Play real 24 kHz neural audio preview directly from the server
  function handlePlayVoicePreview(voice, e) {
    if (e) e.stopPropagation()
    
    // Stop ongoing audio
    if (previewAudioRef.current) {
      previewAudioRef.current.pause()
      previewAudioRef.current = null
    }

    if (previewingVoiceId === voice.id) {
      setPreviewingVoiceId(null)
      return
    }

    setPreviewingVoiceId(voice.id)

    const audioUrl = voice.sampleUrl || `/static/samples/sample_${voice.id}.wav`
    const audio = new Audio(audioUrl)
    previewAudioRef.current = audio

    audio.onended = () => {
      setPreviewingVoiceId(null)
      previewAudioRef.current = null
    }

    audio.onerror = () => {
      setPreviewingVoiceId(null)
      previewAudioRef.current = null
    }

    audio.play().catch(() => {
      setPreviewingVoiceId(null)
    })
  }

  // Handle actual neural synthesis via Parshv backend
  async function handleSynthesize() {
    if (!currentUser && onOpenAuth) {
      onOpenAuth()
      return
    }

    if (!text.trim()) {
      setError('Please enter text to synthesize.')
      return
    }

    setLoading(true)
    setStreamingActive(true)
    setTtfaMs(null)
    setError(null)

    try {
      const result = await synthesizeSpeechStream({
        text,
        voice: selectedVoice,
        language: language || null,
        emotion: emotion || null,
        speed: Number(speed),
        onFirstAudio: (ms) => setTtfaMs(ms),
        onQuota: (rem) => {
          if (onCreditsUpdate) onCreditsUpdate(rem)
        }
      })
      setAudioResult(result)
      if (onCreditsUpdate && result.quotaRemaining !== null && !isNaN(result.quotaRemaining)) {
        onCreditsUpdate(result.quotaRemaining)
      }
      
      // Auto-scroll to ensure output player is clearly visible
      setTimeout(() => {
        audioOutputRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
      }, 100)
    } catch (err) {
      setError(err.message || 'Synthesis failed. Please ensure the Parshv backend is running.')
    } finally {
      setLoading(false)
      setStreamingActive(false)
    }
  }

  // Shortcut Ctrl+Enter
  useEffect(() => {
    function handleKeyDown(e) {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault()
        handleSynthesize()
      }
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [text, selectedVoice, language, emotion, speed, currentUser])

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-8 py-8 selection:bg-orange-100 selection:text-orange-900">
      
      {/* ── Top Hero Header Section ────────────────────────────────────────── */}
      <div className="relative mb-8 flex flex-col md:flex-row md:items-center justify-between gap-6 overflow-hidden">
        
        <div className="max-w-2xl z-10">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-bold text-orange-800 bg-orange-50 border border-orange-200/90 mb-3 shadow-2xs">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="text-orange-600">
              <path d="M2 10v4" />
              <path d="M6 7v10" />
              <path d="M10 4v16" />
              <path d="M14 8v8" />
              <path d="M18 5v14" />
              <path d="M22 10v4" />
            </svg>
            <span>AI Voice Playground</span>
          </div>

          {/* Main Headline */}
          <h1 className="text-3xl sm:text-4xl md:text-5xl font-black text-zinc-950 tracking-tight leading-none mb-3">
            Turn Text into{' '}
            <span className="bg-gradient-to-r from-orange-600 via-amber-600 to-orange-700 bg-clip-text text-transparent">
              Realistic Speech
            </span>
          </h1>

          {/* Subtitle */}
          <p className="text-sm sm:text-base text-zinc-600 leading-relaxed font-normal">
            Explore our ultra-realistic 24 kHz neural voice model. Type, listen, and experience the next generation of Indian AI voice.
          </p>
        </div>

        {/* Decorative Fluid Soundwave SVG (Amber / Orange in warm light theme) */}
        <div className="hidden md:block relative w-72 h-32 pointer-events-none opacity-85 shrink-0">
          <svg viewBox="0 0 300 120" fill="none" xmlns="http://www.w3.org/2000/svg" className="w-full h-full">
            <defs>
              <linearGradient id="waveGrad1" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#EA580C" stopOpacity="0.8" />
                <stop offset="50%" stopColor="#F59E0B" stopOpacity="0.6" />
                <stop offset="100%" stopColor="#D97706" stopOpacity="0.2" />
              </linearGradient>
              <linearGradient id="waveGrad2" x1="100%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stopColor="#F97316" stopOpacity="0.4" />
                <stop offset="100%" stopColor="#EA580C" stopOpacity="0.1" />
              </linearGradient>
            </defs>
            <path 
              d="M10 60 C 60 20, 100 100, 150 50 C 200 0, 240 90, 290 60" 
              stroke="url(#waveGrad1)" 
              strokeWidth="3.5" 
              strokeLinecap="round" 
              fill="none" 
            />
            <path 
              d="M10 65 C 50 90, 90 30, 140 75 C 190 120, 230 40, 290 65" 
              stroke="url(#waveGrad2)" 
              strokeWidth="2.5" 
              strokeLinecap="round" 
              fill="none" 
            />
            <path 
              d="M20 55 C 70 45, 110 80, 160 55 C 210 30, 250 70, 280 55" 
              stroke="#EA580C" 
              strokeWidth="1.2" 
              strokeDasharray="4 4" 
              opacity="0.45" 
              fill="none" 
            />
          </svg>
        </div>

      </div>

      {/* ── Central Studio Card (Exact match to VoiceForge UI in Light Theme) ─── */}
      <div className="bg-white rounded-3xl border border-zinc-200/90 shadow-[0_4px_25px_rgb(0,0,0,0.04)] overflow-hidden mb-8 transition-all">
        
        {/* Card Header Mode Tabs */}
        <div className="flex items-center gap-2 sm:gap-4 px-6 pt-5 pb-3 border-b border-zinc-100 overflow-x-auto text-xs font-bold">
          
          <button
            type="button"
            onClick={() => setActiveMode('tts')}
            className={`flex items-center gap-2 pb-2.5 px-3 rounded-lg transition-all border-b-2 -mb-[13px] ${
              activeMode === 'tts'
                ? 'border-orange-600 text-orange-700 font-extrabold'
                : 'border-transparent text-zinc-500 hover:text-zinc-900'
            }`}
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="text-orange-600">
              <path d="M2 10v4" />
              <path d="M6 7v10" />
              <path d="M10 4v16" />
              <path d="M14 8v8" />
              <path d="M18 5v14" />
              <path d="M22 10v4" />
            </svg>
            <span>Text to Speech</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveMode('cloning')}
            className={`flex items-center gap-2 pb-2.5 px-3 rounded-lg transition-all border-b-2 -mb-[13px] ${
              activeMode === 'cloning'
                ? 'border-orange-600 text-orange-700 font-extrabold'
                : 'border-transparent text-zinc-500 hover:text-zinc-900'
            }`}
          >
            <Mic className="w-3.5 h-3.5" />
            <span>Voice Cloning</span>
            <span className="text-[10px] font-extrabold px-1.5 py-0.2 rounded bg-orange-100 text-orange-800 uppercase tracking-wide">
              Beta
            </span>
          </button>

          <button
            type="button"
            onClick={() => setActiveMode('conversion')}
            className={`flex items-center gap-2 pb-2.5 px-3 rounded-lg transition-all border-b-2 -mb-[13px] ${
              activeMode === 'conversion'
                ? 'border-orange-600 text-orange-700 font-extrabold'
                : 'border-transparent text-zinc-500 hover:text-zinc-900'
            }`}
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Voice Conversion</span>
          </button>

        </div>

        {/* Tab Content Body */}
        {activeMode === 'tts' && (
          <div className="p-6 sm:p-7">
            
            {/* Split 2-Column Layout: Textarea Left, Controls Right */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 mb-6">
              
              {/* Left Column: Text Input & Counter */}
              <div className="lg:col-span-7 flex flex-col justify-between">
                <div className="relative">
                  <textarea
                    rows={8}
                    value={text}
                    onChange={(e) => handleTextChange(e.target.value)}
                    placeholder="Type what you want the AI to say..."
                    maxLength={600}
                    className="w-full bg-[#FAF9F6]/80 hover:bg-[#FAF9F6] focus:bg-white border border-zinc-200/90 rounded-2xl p-4 sm:p-5 text-sm sm:text-base text-zinc-900 placeholder:text-zinc-400 focus:outline-none focus:ring-2 focus:ring-orange-500/20 focus:border-orange-500 transition-all font-normal leading-relaxed resize-none h-64"
                  />
                  
                  {/* Character Counter & Clear button */}
                  <div className="flex items-center justify-between mt-2 px-1">
                    <span className="text-xs text-zinc-400 font-medium">
                      {text.length} / 600 characters
                    </span>
                    <button
                      type="button"
                      onClick={() => setText('')}
                      className="text-xs text-zinc-400 hover:text-zinc-600 transition cursor-pointer"
                    >
                      Clear text
                    </button>
                  </div>
                </div>
              </div>

              {/* Right Column: Voice Card, Language, Speed */}
              <div className="lg:col-span-5 flex flex-col justify-between space-y-4">
                
                {/* Voice Selection Section */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="text-xs font-bold text-zinc-700">Select Voice</label>
                    <button
                      type="button"
                      onClick={() => setIsVoicePickerOpen(true)}
                      className="text-xs font-bold text-orange-600 hover:text-orange-700 flex items-center gap-0.5 transition cursor-pointer"
                    >
                      <span>View all</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  </div>

                  {/* Selected Voice Card (Matching Screenshot) */}
                  <div 
                    onClick={() => setIsVoicePickerOpen(true)}
                    className="group flex items-center justify-between p-3.5 rounded-2xl bg-gradient-to-r from-orange-50/50 to-amber-50/30 border border-orange-200/90 hover:border-orange-300 transition-all cursor-pointer shadow-2xs"
                  >
                    <div className="flex items-center gap-3">
                      {/* Avatar */}
                      <div className="w-11 h-11 rounded-full bg-gradient-to-tr from-orange-500 to-amber-400 flex items-center justify-center text-white text-base font-bold shadow-xs shrink-0 overflow-hidden border-2 border-white">
                        {activeVoice.gender === 'female' ? '👩' : '👨'}
                      </div>
                      <div>
                        <div className="flex items-center gap-1.5">
                          <span className="text-sm font-extrabold text-zinc-950 group-hover:text-orange-700 transition-colors">
                            {activeVoice.name}
                          </span>
                          <span className="text-[10px] text-zinc-400 font-normal">
                            ({activeVoice.devanagari})
                          </span>
                        </div>
                        <span className="text-xs text-zinc-500 font-medium block">
                          {activeVoice.persona}
                        </span>
                      </div>
                    </div>

                    {/* Right side: Audio Play Preview & Checkmark */}
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={(e) => handlePlayVoicePreview(activeVoice, e)}
                        title="Listen to 24 kHz voice sample"
                        className="w-8 h-8 rounded-full bg-orange-600 hover:bg-orange-700 text-white flex items-center justify-center shadow-xs transition transform active:scale-95 cursor-pointer"
                      >
                        {previewingVoiceId === activeVoice.id ? (
                          <Pause className="w-3.5 h-3.5" />
                        ) : (
                          <Play className="w-3.5 h-3.5 fill-white ml-0.5" />
                        )}
                      </button>

                      {/* Selected Checkmark Badge */}
                      <div className="w-5 h-5 rounded-full bg-orange-100 text-orange-700 flex items-center justify-center text-xs">
                        <Check className="w-3.5 h-3.5 stroke-[3]" />
                      </div>
                    </div>
                  </div>
                </div>

                {/* Language Dropdown with Globe Icon */}
                <div>
                  <label className="block text-xs font-bold text-zinc-700 mb-1.5">Language</label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-zinc-400">
                      <Globe className="w-4 h-4" />
                    </div>
                    <select
                      value={language}
                      onChange={(e) => setLanguage(e.target.value)}
                      className="w-full bg-zinc-50 hover:bg-zinc-100/80 focus:bg-white border border-zinc-200/90 rounded-xl pl-10 pr-9 py-2.5 text-xs font-bold text-zinc-800 appearance-none focus:outline-none focus:ring-2 focus:ring-orange-500/20 focus:border-orange-500 transition cursor-pointer"
                    >
                      <option value="hi">Hindi (हिन्दी)</option>
                      <option value="mr">Marathi (मराठी)</option>
                      <option value="en">English (Indian)</option>
                      <option value="">Auto-Detect Indic</option>
                    </select>
                    <div className="absolute inset-y-0 right-0 pr-3.5 flex items-center pointer-events-none text-zinc-400">
                      <ChevronDown className="w-4 h-4" />
                    </div>
                  </div>
                </div>

                {/* Emotion Tone Pills */}
                <div>
                  <label className="block text-xs font-bold text-zinc-700 mb-1.5">Emotion & Prosody</label>
                  <div className="flex flex-wrap gap-1.5">
                    {EMOTIONS.map((em) => {
                      const active = emotion === em.id
                      return (
                        <button
                          key={em.id || 'neutral'}
                          type="button"
                          title={em.desc}
                          onClick={() => setEmotion(em.id)}
                          className={`px-2.5 py-1 rounded-lg text-[11px] font-bold transition border cursor-pointer ${
                            active
                              ? 'bg-orange-600 text-white border-orange-600 shadow-2xs'
                              : 'bg-zinc-50 hover:bg-zinc-100 text-zinc-700 border-zinc-200'
                          }`}
                        >
                          {em.emoji} {em.label}
                        </button>
                      )
                    })}
                  </div>
                </div>

                {/* Speed Slider */}
                <div>
                  <div className="flex items-center justify-between text-xs font-bold text-zinc-700 mb-1.5">
                    <div className="flex items-center gap-1.5">
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="text-zinc-500">
                        <path d="M2 10v4" />
                        <path d="M6 7v10" />
                        <path d="M10 4v16" />
                        <path d="M14 8v8" />
                        <path d="M18 5v14" />
                        <path d="M22 10v4" />
                      </svg>
                      <span>Speed</span>
                    </div>
                    <span className="text-zinc-800 font-extrabold">{Number(speed).toFixed(1)}x</span>
                  </div>

                  <input
                    type="range"
                    min="0.6"
                    max="1.6"
                    step="0.05"
                    value={speed}
                    onChange={(e) => setSpeed(parseFloat(e.target.value))}
                    className="w-full h-1.5 bg-zinc-200 rounded-lg appearance-none cursor-pointer accent-orange-600 focus:outline-none"
                  />
                  <div className="flex justify-between text-[10px] text-zinc-400 mt-1">
                    <span>0.6x (Slow)</span>
                    <span>1.0x (Natural)</span>
                    <span>1.6x (Fast)</span>
                  </div>
                </div>

              </div>

            </div>

            {/* Error Message */}
            {error && (
              <div className="mb-5 p-3 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs font-medium flex items-center gap-2">
                <span>⚠️</span>
                <span>{error}</span>
              </div>
            )}

            {/* Full-Width Generate Speech Button */}
            <button
              type="button"
              onClick={handleSynthesize}
              disabled={loading}
              className="w-full py-3.5 rounded-xl text-sm font-extrabold btn-modern-primary flex items-center justify-center gap-2 shadow-sm transition-all disabled:opacity-70 disabled:cursor-not-allowed group cursor-pointer"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin text-white" />
                  <span>
                    {streamingActive && ttfaMs !== null
                      ? `Playing Live 24 kHz Stream (TTFA: ${ttfaMs} ms)...`
                      : 'Streaming 24 kHz Neural Audio...'}
                  </span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-white ml-0.5 group-hover:scale-110 transition-transform" />
                  <span>Generate Speech</span>
                  <span className="text-[11px] font-normal text-orange-200/90 ml-1">
                    (Ctrl + Enter)
                  </span>
                </>
              )}
            </button>

            {/* ── Generated Speech Audio Player (Directly Below Generate Button) ── */}
            {audioResult && (
              <div ref={audioOutputRef} className="mt-6 pt-4 border-t border-zinc-100">
                <div className="flex items-center justify-between mb-1 px-1">
                  <div className="flex items-center gap-1.5 text-xs font-bold text-emerald-700">
                    <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping" />
                    <span>Audio Generated Successfully</span>
                  </div>
                  <span className="text-[11px] text-zinc-400">Ready to play and download</span>
                </div>
                <AudioPlayer audioData={audioResult} result={audioResult} voice={activeVoice} />
              </div>
            )}

          </div>
        )}

        {/* Tab 2: Voice Cloning (Enterprise Request) */}
        {activeMode === 'cloning' && (
          <div className="p-8 text-center max-w-lg mx-auto">
            <div className="w-14 h-14 rounded-2xl bg-orange-100 text-orange-600 flex items-center justify-center mx-auto mb-4">
              <Mic className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-bold text-zinc-950 mb-2">Custom Indic Brand Voice Cloning</h3>
            <p className="text-xs text-zinc-600 leading-relaxed mb-6">
              Clone a dedicated brand speaker with 30 seconds of clean 24 kHz studio reference audio. Parshv extracts a 256-dimensional latent style vector tuned for native Hindi, Marathi, and Indian English.
            </p>
            <div className="flex flex-wrap items-center justify-center gap-3">
              {onOpenTopup && (
                <button
                  type="button"
                  onClick={onOpenTopup}
                  className="btn-modern-primary px-5 py-2.5 rounded-xl text-xs font-bold cursor-pointer"
                >
                  Request Custom Voice Access
                </button>
              )}
              <button 
                type="button" 
                onClick={() => setActiveMode('tts')}
                className="btn-modern-secondary px-5 py-2.5 rounded-xl text-xs font-bold cursor-pointer"
              >
                Back to Text to Speech
              </button>
            </div>
          </div>
        )}

        {/* Tab 3: Voice Conversion */}
        {activeMode === 'conversion' && (
          <div className="p-8 text-center max-w-lg mx-auto">
            <div className="w-14 h-14 rounded-2xl bg-amber-100 text-amber-700 flex items-center justify-center mx-auto mb-4">
              <RefreshCw className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-bold text-zinc-950 mb-2">Multi-Persona Voice Switching</h3>
            <p className="text-xs text-zinc-600 leading-relaxed mb-6">
              Switch instantaneously between any of our {VOICES.length} native Parshv personas while preserving original emotional dynamics and 24 kHz studio clarity.
            </p>
            <div className="flex flex-wrap items-center justify-center gap-3">
              {onOpenVoicesPage && (
                <button
                  type="button"
                  onClick={onOpenVoicesPage}
                  className="btn-modern-primary px-5 py-2.5 rounded-xl text-xs font-bold cursor-pointer"
                >
                  Browse All {VOICES.length} Voices
                </button>
              )}
              <button 
                type="button" 
                onClick={() => setActiveMode('tts')}
                className="btn-modern-secondary px-5 py-2.5 rounded-xl text-xs font-bold cursor-pointer"
              >
                Back to Text to Speech
              </button>
            </div>
          </div>
        )}

      </div>

      {/* ── Bottom "Try Some Examples" Section ─────────────────────────────── */}
      <div>
        
        {/* Section Header */}
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-orange-600 fill-orange-600/30" />
            <h2 className="text-sm font-extrabold text-zinc-900 tracking-tight">
              Try Some Examples
            </h2>
          </div>

          <button
            type="button"
            onClick={() => setIsVoicePickerOpen(true)}
            className="text-xs font-bold text-zinc-500 hover:text-orange-600 transition flex items-center gap-1 cursor-pointer"
          >
            <span>Or explore more voices</span>
            <span>→</span>
          </button>
        </div>

        {/* 4 Example Horizontal Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
          {examples.map((item, idx) => (
            <div
              key={idx}
              onClick={() => {
                setText(item.text)
                setSelectedVoice(item.voice)
                setLanguage(item.lang)
              }}
              className="group flex items-center justify-between p-3.5 rounded-2xl bg-white hover:bg-orange-50/50 border border-zinc-200/90 hover:border-orange-300 transition-all cursor-pointer shadow-2xs hover:shadow-xs"
            >
              <div className="flex items-center gap-2.5 overflow-hidden">
                <button
                  type="button"
                  className="w-7 h-7 rounded-full bg-zinc-100 group-hover:bg-orange-600 group-hover:text-white text-zinc-600 flex items-center justify-center shrink-0 transition"
                >
                  <Play className="w-3 h-3 fill-current ml-0.5" />
                </button>
                <span className="text-xs font-bold text-zinc-800 group-hover:text-orange-950 truncate transition-colors">
                  {item.title}
                </span>
              </div>

              {/* Mini Soundwave Graphic */}
              <div className="flex items-center gap-0.5 shrink-0 opacity-40 group-hover:opacity-90 transition-opacity pl-2">
                <span className="w-0.5 h-2 bg-orange-600 rounded-full" />
                <span className="w-0.5 h-3.5 bg-orange-600 rounded-full" />
                <span className="w-0.5 h-5 bg-orange-600 rounded-full" />
                <span className="w-0.5 h-3 bg-orange-600 rounded-full" />
                <span className="w-0.5 h-1.5 bg-orange-600 rounded-full" />
              </div>
            </div>
          ))}
        </div>

      </div>

      {/* ── Voice Picker Modal Drawer (All 7 Native Voices) ────────────────── */}
      {isVoicePickerOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-zinc-950/40 backdrop-blur-xs animate-in fade-in duration-150">
          <div className="bg-white rounded-3xl border border-zinc-200 shadow-2xl max-w-2xl w-full p-6 max-h-[85vh] flex flex-col overflow-hidden animate-in zoom-in-95 duration-150">
            
            {/* Modal Header */}
            <div className="flex items-center justify-between pb-4 mb-4 border-b border-zinc-100">
              <div>
                <h3 className="text-base font-black text-zinc-950">Select Voice Persona</h3>
                <p className="text-xs text-zinc-500">{VOICES.length} Native 24 kHz Neural Voice Checkpoints</p>
              </div>
              <button
                type="button"
                onClick={() => setIsVoicePickerOpen(false)}
                className="w-8 h-8 rounded-full bg-zinc-100 hover:bg-zinc-200 text-zinc-600 flex items-center justify-center transition cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {/* Voices List */}
            <div className="space-y-2 overflow-y-auto pr-1 flex-1">
              {VOICES.map((v) => {
                const isSelected = selectedVoice === v.id
                return (
                  <div
                    key={v.id}
                    onClick={() => handleSelectVoice(v.id)}
                    className={`flex items-center justify-between p-3.5 rounded-2xl border transition-all cursor-pointer ${
                      isSelected
                        ? 'bg-orange-50 border-orange-300 shadow-2xs'
                        : 'bg-zinc-50/70 hover:bg-zinc-100/80 border-zinc-200/80'
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-orange-500 to-amber-400 flex items-center justify-center text-white text-base font-bold shadow-xs shrink-0">
                        {v.gender === 'female' ? '👩' : '👨'}
                      </div>
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="text-sm font-bold text-zinc-950">{v.name}</span>
                          <span className="text-xs text-zinc-400 font-medium">({v.devanagari})</span>
                          <span className="text-[10px] font-bold px-1.5 py-0.2 rounded bg-orange-100 text-orange-800">
                            {v.langLabel}
                          </span>
                        </div>
                        <p className="text-xs text-zinc-500 mt-0.5">{v.desc}</p>
                      </div>
                    </div>

                    <div className="flex items-center gap-2 pl-3 shrink-0">
                      <button
                        type="button"
                        onClick={(e) => handlePlayVoicePreview(v, e)}
                        title="Listen to 24 kHz voice sample"
                        className="w-8 h-8 rounded-full bg-white hover:bg-orange-50 text-orange-600 border border-zinc-200 flex items-center justify-center shadow-2xs transition cursor-pointer"
                      >
                        {previewingVoiceId === v.id ? (
                          <Pause className="w-3.5 h-3.5" />
                        ) : (
                          <Play className="w-3.5 h-3.5 fill-current ml-0.5" />
                        )}
                      </button>

                      {isSelected && (
                        <div className="w-6 h-6 rounded-full bg-orange-600 text-white flex items-center justify-center text-xs">
                          <Check className="w-3.5 h-3.5 stroke-[3]" />
                        </div>
                      )}
                    </div>
                  </div>
                )
              })}
            </div>

          </div>
        </div>
      )}

    </div>
  )
}
