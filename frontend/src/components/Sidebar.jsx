import React from 'react'
import { 
  Home, Play, Box, Mic, BarChart3, Key, Settings, Sparkles, 
  ChevronDown, BookOpen, Layers, LogIn, LogOut, UserCheck, ShieldCheck
} from 'lucide-react'
import { VOICES } from '../api.js'

export default function Sidebar({ 
  activeTab, 
  setActiveTab, 
  onOpenTopup, 
  credits, 
  currentUser, 
  onOpenAuth, 
  onLogout 
}) {
  const navItems = [
    { id: 'home', label: 'Landing Page', icon: Home },
    { id: 'playground', label: 'Playground', icon: Play },
    { id: 'models', label: 'Models', icon: Box },
    { id: 'voices', label: 'Voices', icon: Mic },
    { id: 'usage', label: 'Usage', icon: BarChart3 },
    { id: 'apikeys', label: 'API Keys', icon: Key },
    { id: 'docs', label: 'Developers', icon: BookOpen },
    { id: 'settings', label: 'Settings', icon: Settings },
  ]

  return (
    <aside className="w-64 bg-white border-r border-zinc-200/90 flex flex-col justify-between shrink-0 min-h-screen p-4 select-none sticky top-0 h-screen z-30">
      
      {/* Top Brand Logo */}
      <div>
        <div 
          onClick={() => setActiveTab('home')}
          className="flex items-center gap-2.5 px-3 py-2.5 mb-6 cursor-pointer group"
        >
          {/* Parshv Soundwave Icon */}
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-amber-600 to-orange-600 flex items-center justify-center text-white shadow-sm shadow-orange-600/25 group-hover:scale-105 transition-transform">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M2 10v4" />
              <path d="M6 7v10" />
              <path d="M10 4v16" />
              <path d="M14 8v8" />
              <path d="M18 5v14" />
              <path d="M22 10v4" />
            </svg>
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <span className="font-extrabold text-base tracking-tight text-zinc-950">
                Parshv<span className="text-orange-600">AI</span>
              </span>
              <span className="text-[9px] font-bold px-1.5 py-0.5 rounded-full bg-orange-100 text-orange-800 uppercase tracking-wider">
                24kHz
              </span>
            </div>
            <span className="block text-[11px] text-zinc-400 font-medium">Neural Voice Studio</span>
          </div>
        </div>

        {/* Sidebar Nav Items */}
        <nav className="space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon
            const isActive = activeTab === item.id
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => setActiveTab(item.id)}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-bold transition-all duration-150 ${
                  isActive
                    ? 'bg-orange-50 text-orange-700 shadow-2xs border border-orange-200/80'
                    : 'text-zinc-600 hover:text-zinc-950 hover:bg-zinc-100/80'
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? 'text-orange-600 fill-orange-600/20' : 'text-zinc-400'}`} />
                <span className="tracking-wide">{item.label}</span>
                {item.id === 'voices' && (
                  <span className="ml-auto text-[10px] font-bold px-1.5 py-0.2 rounded-full bg-zinc-100 text-zinc-500">
                    {VOICES.length}
                  </span>
                )}
              </button>
            )
          })}

          {/* Admin Console for Admin Users */}
          {currentUser?.role === 'admin' && (
            <button
              key="admin"
              type="button"
              onClick={() => setActiveTab('admin')}
              className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-bold transition-all duration-150 ${
                activeTab === 'admin'
                  ? 'bg-orange-50 text-orange-700 shadow-2xs border border-orange-200/80'
                  : 'text-zinc-600 hover:text-zinc-950 hover:bg-zinc-100/80'
              }`}
            >
              <ShieldCheck className={`w-4 h-4 ${activeTab === 'admin' ? 'text-orange-600 fill-orange-600/20' : 'text-orange-500'}`} />
              <span className="tracking-wide">Admin Console</span>
              <span className="ml-auto text-[9px] font-black px-1.5 py-0.5 rounded-full bg-orange-100 text-orange-800 uppercase">
                Admin
              </span>
            </button>
          )}
        </nav>
      </div>

      {/* Bottom Area: Upgrade Card & Profile Pill */}
      <div className="space-y-3 pt-4 border-t border-zinc-100">
        
        {/* Upgrade Card (Warm Amber Light Theme) */}
        <div className="p-4 rounded-2xl bg-gradient-to-b from-orange-50/70 to-amber-50/40 border border-orange-200/80 shadow-2xs">
          <div className="flex items-center gap-1.5 mb-1.5 text-orange-700">
            <Sparkles className="w-3.5 h-3.5 fill-orange-600 text-orange-600" />
            <span className="text-xs font-extrabold">Upgrade to Pro</span>
          </div>
          <p className="text-[11px] text-zinc-600 leading-relaxed mb-3">
            Get more credits, premium voices and advanced features.
          </p>
          <button
            type="button"
            onClick={onOpenTopup}
            className="w-full py-2 rounded-xl text-xs font-bold btn-modern-primary flex items-center justify-center gap-1 shadow-xs"
          >
            <span>Upgrade →</span>
          </button>
        </div>

        {/* User Profile / Auth State Pill */}
        {currentUser ? (
          <div className="flex items-center justify-between p-2 rounded-xl bg-zinc-50 border border-zinc-200/80">
            <div className="flex items-center gap-2.5 min-w-0">
              <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-orange-600 to-amber-500 text-white font-black text-xs flex items-center justify-center shadow-xs shrink-0">
                {currentUser.name ? currentUser.name[0].toUpperCase() : 'U'}
              </div>
              <div className="text-left min-w-0">
                <span className="block text-xs font-bold text-zinc-900 leading-tight truncate">
                  {currentUser.name}
                </span>
                <span className="block text-[10px] text-zinc-400 capitalize">
                  {currentUser.role || 'Member'}
                </span>
              </div>
            </div>
            <button
              type="button"
              title="Sign Out"
              onClick={onLogout}
              className="p-1 rounded-lg text-zinc-400 hover:text-red-600 hover:bg-red-50 transition shrink-0"
            >
              <LogOut className="w-3.5 h-3.5" />
            </button>
          </div>
        ) : (
          <button
            type="button"
            onClick={onOpenAuth}
            className="w-full flex items-center justify-center gap-2 p-2.5 rounded-xl bg-orange-50 border border-orange-200 text-orange-900 text-xs font-extrabold hover:bg-orange-100 transition shadow-2xs"
          >
            <LogIn className="w-4 h-4 text-orange-600" />
            <span>Sign In / Register</span>
          </button>
        )}

      </div>

    </aside>
  )
}
