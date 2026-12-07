import React, { useState } from 'react'
import { Sparkles, Activity, FileText, ExternalLink, Menu, X, ArrowUpRight, Zap, ShieldCheck } from 'lucide-react'
import { VOICES } from '../api.js'

export default function Navbar({ activePage, setActivePage, serverStatus, credits, onOpenTopup, currentUser, onOpenAuth, onLogout }) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const isOnline = serverStatus?.status === 'online'

  const navItems = [
    { id: 'home', label: 'Home' },
    { id: 'products', label: 'Products' },
    { id: 'models', label: 'Models' },
    { id: 'voices', label: `Voices (${VOICES.length})` },
    { id: 'playground', label: 'Playground' },
    { id: 'docs', label: 'Developers' },
    { id: 'request-quota', label: 'Request Quota' },
    { id: 'contact', label: 'Company' },
  ]

  return (
    <header className="sticky top-0 z-50 bg-white/80 backdrop-blur-xl border-b border-zinc-200/80 shadow-[0_1px_3px_rgba(0,0,0,0.02)]">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        
        {/* Modern Brand Logo */}
        <div 
          onClick={() => setActivePage('home')}
          className="flex items-center gap-2.5 cursor-pointer select-none group flex-shrink-0"
        >
          <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-orange-600 to-amber-500 flex items-center justify-center text-white shadow-sm shadow-orange-600/30 group-hover:scale-105 transition-transform duration-200">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/>
              <path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
              <line x1="12" y1="19" x2="12" y2="23"/>
              <line x1="8" y1="23" x2="16" y2="23"/>
            </svg>
          </div>
          <div className="flex items-center gap-2">
            <span className="font-extrabold text-lg tracking-tight text-zinc-950">
              Parshv<span className="text-orange-600">AI</span>
            </span>
            <span className="hidden sm:inline-flex items-center text-[10px] uppercase font-bold tracking-widest px-2 py-0.5 rounded-full bg-orange-50 text-orange-700 border border-orange-200/80 shadow-2xs">
              24 kHz
            </span>
          </div>
        </div>

        {/* Desktop Navigation Links */}
        <nav className="hidden lg:flex items-center p-1 rounded-full bg-zinc-100/80 border border-zinc-200/80 shadow-2xs">
          {navItems.map((item) => (
            <button
              key={item.id}
              onClick={() => {
                if (item.id === 'request-quota') {
                  onOpenTopup()
                } else {
                  setActivePage(item.id)
                }
              }}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold transition-all duration-150 ${
                activePage === item.id
                  ? 'bg-white text-zinc-950 font-bold shadow-xs border border-zinc-200/60'
                  : 'text-zinc-600 hover:text-zinc-950 hover:bg-white/50'
              }`}
            >
              {item.label}
            </button>
          ))}
        </nav>

        {/* Right Actions: Credits Pill + CTA */}
        <div className="flex items-center gap-2 sm:gap-3">
          
          {/* Character Quota Pill */}
          <div className="flex items-center gap-1.5 pl-3 pr-1 py-1 rounded-full bg-white border border-zinc-200 text-xs shadow-2xs">
            <Zap className="w-3.5 h-3.5 text-orange-600 fill-orange-600" />
            <span className="font-bold font-mono text-zinc-800 text-[11px]">{Math.round(credits || 0).toLocaleString()} chars</span>
            <button 
              onClick={onOpenTopup}
              className="ml-1 text-[11px] font-bold px-2 py-0.5 rounded-full bg-orange-600 hover:bg-orange-700 text-white transition-all shadow-2xs active:scale-95"
            >
              + Quota
            </button>
          </div>

          {/* Status Dot */}
          <div 
            title={isOnline ? 'Neural Model Active (CUDA FP16)' : 'Connecting to Server...'}
            className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-white border border-zinc-200 text-[11px] text-zinc-600 shadow-2xs"
          >
            <span className={`w-2 h-2 rounded-full ${isOnline ? 'bg-emerald-500 ring-2 ring-emerald-500/20' : 'bg-red-400'}`} />
            <span className="font-medium text-[11px]">{isOnline ? 'Online' : 'Offline'}</span>
          </div>

          {/* Admin shortcut if logged in as admin */}
          {currentUser?.role === 'admin' && (
            <button
              onClick={() => setActivePage('admin')}
              className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-orange-50 border border-orange-200 text-orange-900 hover:bg-orange-100 transition shadow-2xs"
            >
              <ShieldCheck className="w-3.5 h-3.5 text-orange-600" />
              <span>Admin Console</span>
            </button>
          )}

          {/* Modern Primary CTA */}
          <button
            onClick={() => setActivePage('playground')}
            className="hidden sm:inline-flex items-center gap-1 px-4 py-2 rounded-xl text-xs font-bold btn-modern-primary active:scale-95 shadow-sm"
          >
            <span>Get started</span>
            <ArrowUpRight className="w-3.5 h-3.5 opacity-80" />
          </button>

          {/* User Sign In / Account */}
          {currentUser ? (
            <button
              onClick={onLogout}
              className="hidden sm:inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold bg-zinc-100 hover:bg-zinc-200 text-zinc-700 transition"
            >
              <span>Sign Out</span>
            </button>
          ) : (
            <button
              onClick={() => onOpenAuth && onOpenAuth()}
              className="hidden sm:inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold border border-zinc-200 text-zinc-800 hover:bg-zinc-100 transition shadow-2xs"
            >
              <span>Sign In</span>
            </button>
          )}

          {/* Mobile hamburger */}
          <button 
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="lg:hidden p-2 rounded-xl text-zinc-600 hover:text-zinc-950 hover:bg-zinc-100 transition"
          >
            {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>

        </div>

      </div>

      {/* Mobile Navigation Dropdown */}
      {mobileMenuOpen && (
        <div className="lg:hidden px-4 pt-2 pb-4 border-t border-zinc-200 bg-white/95 backdrop-blur-xl shadow-xl flex flex-col gap-1 animate-in fade-in duration-150">
          {navItems.map((item) => (
            <button
              key={item.id}
              onClick={() => {
                if (item.id === 'request-quota') {
                  onOpenTopup()
                } else {
                  setActivePage(item.id)
                }
                setMobileMenuOpen(false)
              }}
              className={`text-left px-3 py-2 rounded-xl text-sm font-semibold transition ${
                activePage === item.id
                  ? 'bg-orange-50 text-orange-700 font-bold border border-orange-200/80'
                  : 'text-zinc-600 hover:bg-zinc-100'
              }`}
            >
              {item.label}
            </button>
          ))}
          <div className="pt-3 mt-2 border-t border-zinc-100 flex items-center justify-between gap-2 flex-wrap">
            <span className="text-xs text-zinc-500 font-medium">Quota: {Math.round(credits || 0).toLocaleString()} chars</span>
            <div className="flex items-center gap-2">
              {currentUser?.role === 'admin' && (
                <button
                  onClick={() => {
                    setActivePage('admin')
                    setMobileMenuOpen(false)
                  }}
                  className="px-3 py-2 rounded-xl text-xs font-bold bg-orange-50 border border-orange-200 text-orange-900"
                >
                  Admin
                </button>
              )}
              {currentUser ? (
                <button
                  onClick={() => {
                    onLogout()
                    setMobileMenuOpen(false)
                  }}
                  className="px-3 py-2 rounded-xl text-xs font-bold bg-zinc-100 text-zinc-700"
                >
                  Sign Out
                </button>
              ) : (
                <button
                  onClick={() => {
                    onOpenAuth && onOpenAuth()
                    setMobileMenuOpen(false)
                  }}
                  className="px-3 py-2 rounded-xl text-xs font-bold border border-zinc-200 text-zinc-800"
                >
                  Sign In
                </button>
              )}
              <button
                onClick={() => {
                  setActivePage('playground')
                  setMobileMenuOpen(false)
                }}
                className="px-4 py-2 rounded-xl text-xs font-bold btn-modern-primary"
              >
                Get started
              </button>
            </div>
          </div>
        </div>
      )}
    </header>
  )
}
