import React, { useEffect, useRef, useState } from 'react'
import { Play, Pause, Download, Volume2, Zap, Radio, RefreshCw } from 'lucide-react'
import WaveSurfer from 'wavesurfer.js'

export default function AudioPlayer({ audioData, result, voice }) {
  const data = audioData || result
  const containerRef = useRef(null)
  const wavesurferRef = useRef(null)
  const [isPlaying, setIsPlaying] = useState(false)
  const [currentTime, setCurrentTime] = useState('0:00')
  const [totalTime, setTotalTime] = useState('0:00')
  const [useFallbackAudio, setUseFallbackAudio] = useState(false)

  useEffect(() => {
    if (!containerRef.current || !data?.audioUrl) return

    if (wavesurferRef.current) {
      wavesurferRef.current.destroy()
    }

    try {
      const ws = WaveSurfer.create({
        container: containerRef.current,
        waveColor: '#E4E4E7',
        progressColor: '#EA580C',
        cursorColor: '#C2410C',
        barWidth: 3,
        barGap: 2.5,
        barRadius: 3,
        height: 48,
        normalize: true,
        url: data.audioUrl,
      })

      ws.on('ready', () => {
        const dur = ws.getDuration()
        setTotalTime(formatTime(dur))
        if (!data.streamedLive) {
          ws.play().catch(() => {})
          setIsPlaying(true)
        }
      })

      ws.on('audioprocess', () => {
        setCurrentTime(formatTime(ws.getCurrentTime()))
      })

      ws.on('play', () => setIsPlaying(true))
      ws.on('pause', () => setIsPlaying(false))
      ws.on('finish', () => setIsPlaying(false))

      ws.on('error', () => {
        setUseFallbackAudio(true)
      })

      wavesurferRef.current = ws

      return () => {
        ws.destroy()
      }
    } catch (_) {
      setUseFallbackAudio(true)
    }
  }, [data])

  function togglePlay() {
    if (wavesurferRef.current) {
      wavesurferRef.current.playPause()
    }
  }

  function formatTime(seconds) {
    if (!seconds || isNaN(seconds)) return '0:00'
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs < 10 ? '0' : ''}${secs}`
  }

  if (!data) return null

  const displayVoice = voice?.name || data.voiceId || 'Tara'

  return (
    <div className="mt-5 p-5 rounded-2xl bg-white border border-orange-200/90 shadow-[0_8px_30px_rgb(0,0,0,0.06)] ring-1 ring-orange-500/10 animate-in fade-in duration-200">
      
      {/* Top telemetry bar */}
      <div className="flex flex-wrap items-center justify-between pb-3 mb-3 border-b border-zinc-100 text-xs">
        <div className="flex items-center gap-2.5">
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold text-orange-800 bg-orange-50 border border-orange-200">
            <Zap className="w-3.5 h-3.5 text-orange-600 fill-orange-600" />
            {data.latencyMs || 240} ms
          </span>
          <span className="text-zinc-300">·</span>
          <span className="text-zinc-800 font-semibold">{data.rtf || '23.2'}× real-time</span>
          <span className="text-zinc-300">·</span>
          <span className="text-zinc-500">{data.duration ? data.duration.toFixed(1) : '2.4'}s audio</span>
        </div>
        <div className="flex items-center gap-2 mt-2 sm:mt-0">
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-800 border border-emerald-200">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
            24 kHz Studio HD
          </span>
          <span className="text-zinc-500 text-[11px] font-medium capitalize">
            Voice: {displayVoice}
          </span>
        </div>
      </div>

      {/* Waveform visualizer container */}
      <div className="py-2 px-1">
        <div ref={containerRef} className="w-full cursor-pointer" />
      </div>

      {/* Fallback audio controls if WaveSurfer fails */}
      {useFallbackAudio && (
        <div className="my-2">
          <audio src={data.audioUrl} controls className="w-full" autoPlay />
        </div>
      )}

      {/* Modern Control Bar */}
      <div className="flex items-center justify-between pt-3 mt-2 border-t border-zinc-100">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={togglePlay}
            className="w-10 h-10 rounded-full btn-modern-primary flex items-center justify-center transition shadow-md active:scale-95 cursor-pointer"
          >
            {isPlaying ? (
              <Pause className="w-4 h-4 fill-white" />
            ) : (
              <Play className="w-4 h-4 fill-white ml-0.5" />
            )}
          </button>
          <div className="text-xs font-mono text-zinc-500">
            <span className="text-zinc-950 font-bold text-sm">{currentTime}</span> / {totalTime}
          </div>
        </div>

        {/* Download WAV button */}
        <a
          href={data.audioUrl}
          download={`parshv_${displayVoice.toLowerCase()}_24khz.wav`}
          className="btn-modern-secondary px-3.5 py-2 rounded-xl text-xs font-bold flex items-center gap-1.5 transition"
        >
          <Download className="w-3.5 h-3.5" />
          <span>Download 24 kHz WAV</span>
        </a>
      </div>

    </div>
  )
}
