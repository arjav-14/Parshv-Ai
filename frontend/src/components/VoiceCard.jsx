import React from 'react'
import { Volume2, Check } from 'lucide-react'

export default function VoiceCard({ voice, selected, onSelect }) {
  const isSelected = selected === voice.id

  return (
    <div
      onClick={() => onSelect(voice.id)}
      className={`group relative p-4 rounded-2xl border cursor-pointer transition-all duration-200 select-none ${
        isSelected
          ? 'bg-gradient-to-b from-orange-50/70 to-white border-orange-500 shadow-[0_4px_20px_-4px_rgba(234,88,12,0.15)] ring-1 ring-orange-500/30'
          : 'bg-white hover:bg-zinc-50/80 border-zinc-200/90 hover:border-zinc-300 shadow-[0_1px_3px_rgba(0,0,0,0.02)] hover:shadow-md hover:-translate-y-0.5'
      }`}
    >
      {/* Top row */}
      <div className="flex items-start justify-between mb-2.5">
        <div className="flex items-center gap-3">
          <div className={`w-10 h-10 rounded-xl flex items-center justify-center text-base transition-transform group-hover:scale-105 ${
            isSelected 
              ? 'bg-gradient-to-tr from-orange-600 to-amber-500 text-white shadow-sm shadow-orange-600/30' 
              : 'bg-zinc-100 text-zinc-700 group-hover:bg-orange-50 group-hover:text-orange-700'
          }`}>
            {voice.gender === 'female' ? '👩' : '👨'}
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <h3 className="font-bold text-sm text-zinc-950 group-hover:text-orange-700 transition-colors">
                {voice.name}
              </h3>
              <span className="text-xs text-zinc-400 font-medium">({voice.devanagari})</span>
            </div>
            <p className="text-[11px] text-zinc-500 font-medium">{voice.persona}</p>
          </div>
        </div>

        {/* Selected badge / Equalizer animation */}
        {isSelected ? (
          <div className="flex items-center gap-1.5 px-2 py-0.5 rounded-full bg-orange-100/80 border border-orange-200">
            <span className="flex items-end gap-0.5 h-2.5">
              <span className="w-0.5 h-2 bg-orange-600 rounded-full animate-pulse" />
              <span className="w-0.5 h-3 bg-orange-600 rounded-full animate-bounce" />
              <span className="w-0.5 h-1.5 bg-orange-600 rounded-full animate-pulse" />
            </span>
            <span className="text-[10px] font-bold text-orange-700">Active</span>
          </div>
        ) : (
          <div className="w-6 h-6 rounded-full border border-zinc-200 flex items-center justify-center text-zinc-300 group-hover:border-zinc-300 group-hover:text-zinc-500 transition">
            <Volume2 className="w-3 h-3" />
          </div>
        )}
      </div>

      {/* Description */}
      <p className="text-xs text-zinc-600 line-clamp-2 leading-relaxed mb-3 font-normal">
        {voice.desc}
      </p>

      {/* Modern Badges */}
      <div className="flex items-center gap-1.5">
        <span className={`text-[10px] font-bold px-2 py-0.5 rounded-md uppercase tracking-wider ${
          voice.lang === 'hi' 
            ? 'bg-orange-50 text-orange-700 border border-orange-200' 
            : voice.lang === 'mr'
            ? 'bg-purple-50 text-purple-700 border border-purple-200'
            : 'bg-blue-50 text-blue-700 border border-blue-200'
        }`}>
          {voice.langLabel}
        </span>
        <span className="text-[10px] font-medium text-zinc-600 px-2 py-0.5 rounded-md bg-zinc-100 border border-zinc-200">
          {voice.gender === 'female' ? 'Female' : 'Male'}
        </span>
      </div>
    </div>
  )
}
