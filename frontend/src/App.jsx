import React, { useEffect, useState } from 'react'
import Navbar from './components/Navbar.jsx'
import Sidebar from './components/Sidebar.jsx'
import Studio from './components/Studio.jsx'
import HomePage from './pages/HomePage.jsx'
import ProductsPage from './pages/ProductsPage.jsx'
import ModelsPage from './pages/ModelsPage.jsx'
import VoicesPage from './pages/VoicesPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import CompanyPage from './pages/CompanyPage.jsx'
import DeveloperPortal from './pages/DeveloperPortal.jsx'
import AdminDashboard from './pages/AdminDashboard.jsx'
import TopupModal from './components/TopupModal.jsx'
import AuthModal from './components/AuthModal.jsx'
import { checkServerHealth, getStoredUser, fetchCurrentUser, logoutUser } from './api.js'
import { Sparkles, Sliders, Volume2, ShieldCheck, Zap, LogIn, Lock, ArrowUpRight } from 'lucide-react'

const ROUTE_TO_PAGE = {
  '/': 'home',
  '/admin': 'admin',
  '/dashboard': 'apikeys',
  '/playground': 'playground',
  '/voices': 'voices',
  '/models': 'models',
  '/products': 'products',
  '/usage': 'usage',
  '/apikeys': 'apikeys',
  '/developers': 'docs',
  '/contact': 'contact',
  '/settings': 'settings',
}

function getInitialPage() {
  if (typeof window === 'undefined') return 'home'
  const path = window.location.pathname.toLowerCase().replace(/\/+$/, '') || '/'
  return ROUTE_TO_PAGE[path] || 'home'
}

export default function App() {
  const [activePage, setActivePageState] = useState(() => getInitialPage())
  const [selectedVoice, setSelectedVoice] = useState('diya')
  const [serverStatus, setServerStatus] = useState(null)
  const [currentUser, setCurrentUser] = useState(() => getStoredUser())
  const [credits, setCredits] = useState(() => (getStoredUser()?.credits ?? 5000))
  const [isTopupOpen, setIsTopupOpen] = useState(false)
  const [isAuthOpen, setIsAuthOpen] = useState(false)
  const [authMode, setAuthMode] = useState('login')

  function setActivePage(page) {
    setActivePageState(page)
    if (typeof window !== 'undefined') {
      const targetPath = page === 'home' ? '/' : (page === 'docs' ? '/developers' : `/${page}`)
      if (window.location.pathname !== targetPath) {
        window.history.replaceState(null, '', targetPath)
      }
    }
  }

  useEffect(() => {
    checkServerHealth().then((data) => setServerStatus(data))
    const interval = setInterval(() => {
      checkServerHealth().then((data) => setServerStatus(data))
    }, 15000)

    // Verify existing stored session silently
    fetchCurrentUser().then((u) => {
      if (u) {
        setCurrentUser(u)
        setCredits(u.credits)
      } else {
        setCurrentUser(null)
      }
    })

    return () => clearInterval(interval)
  }, [])

  function handleCreditsUpdate(newBalance) {
    if (typeof newBalance === 'number' && !isNaN(newBalance)) {
      setCredits(newBalance)
      setCurrentUser((prev) => {
        if (!prev) return prev
        const updated = { ...prev, credits: newBalance }
        try {
          localStorage.setItem('parshv_user', JSON.stringify(updated))
        } catch (_) {}
        return updated
      })
    }
  }

  function handleTopupSuccess(amount) {
    const addition = amount >= 1000 ? amount : amount * 1000
    setCredits((prev) => prev + addition)
    if (currentUser) {
      setCurrentUser(prev => ({ ...prev, credits: (prev.credits || 0) + addition }))
    }
  }

  function handleAuthSuccess(user) {
    setCurrentUser(user)
    if (user?.credits !== undefined) {
      setCredits(user.credits)
    }
  }

  async function handleLogout() {
    await logoutUser()
    setCurrentUser(null)
    setCredits(5000)
    if (activePage === 'admin') {
      setActivePage('home')
    }
  }

  const isServerOnline = serverStatus && serverStatus.status !== 'offline'

  // Determine if current page is marketing/landing or studio/workspace
  const isMarketingView = ['home', 'products', 'contact'].includes(activePage)

  return (
    <div className="min-h-screen bg-[#FAFAF9] text-[#09090B] flex flex-col font-sans selection:bg-orange-100 selection:text-orange-900">
      
      {/* ─────────────────────────────────────────────────────────────
          1. MARKETING / LANDING VIEW (With Top Navbar)
          ───────────────────────────────────────────────────────────── */}
      {isMarketingView ? (
        <div className="min-h-screen flex flex-col">
          {/* Top Modern Navbar */}
          <Navbar
            activePage={activePage}
            setActivePage={setActivePage}
            serverStatus={serverStatus}
            credits={credits}
            onOpenTopup={() => setIsTopupOpen(true)}
            currentUser={currentUser}
            onOpenAuth={() => { setAuthMode('login'); setIsAuthOpen(true); }}
            onLogout={handleLogout}
          />

          {/* Marketing Pages Body */}
          <main className="flex-1">
            {activePage === 'home' && (
              <HomePage 
                setActivePage={setActivePage} 
                setSelectedVoice={setSelectedVoice} 
              />
            )}

            {activePage === 'products' && (
              <ProductsPage setActivePage={setActivePage} />
            )}

            {activePage === 'contact' && (
              <CompanyPage />
            )}
          </main>

          {/* Clean Light Footer */}
          <footer className="py-10 px-6 bg-white border-t border-zinc-200/80 text-xs text-zinc-500">
            <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
              <div className="flex items-center gap-2">
                <span className="font-extrabold text-zinc-950 text-sm">
                  Parshv<span className="text-orange-600">AI</span>
                </span>
                <span>·</span>
                <span>Indic 24 kHz Neural Voice Platform</span>
              </div>
              <div className="flex items-center gap-6">
                <button onClick={() => setActivePage('playground')} className="hover:text-zinc-950 transition font-semibold">Playground</button>
                <button onClick={() => setActivePage('models')} className="hover:text-zinc-950 transition font-semibold">Models</button>
                <button onClick={() => setActivePage('docs')} className="hover:text-zinc-950 transition font-semibold">Developer API</button>
                <button onClick={() => setIsTopupOpen(true)} className="hover:text-zinc-950 transition font-semibold">Request Quota</button>
              </div>
              <div>
                © 2026 Parshv AI. Built for India.
              </div>
            </div>
          </footer>
        </div>
      ) : (
        /* ─────────────────────────────────────────────────────────────
            2. STUDIO / WORKSPACE VIEW (With Left Sidebar)
            ───────────────────────────────────────────────────────────── */
        <div className="flex min-h-screen">
          
          {/* Left Sidebar Navigation */}
          <Sidebar
            activeTab={activePage}
            setActiveTab={setActivePage}
            onOpenTopup={() => setIsTopupOpen(true)}
            credits={credits}
            currentUser={currentUser}
            onOpenAuth={() => { setAuthMode('login'); setIsAuthOpen(true); }}
            onLogout={handleLogout}
          />

          {/* Main Content Area on the Right */}
          <div className="flex-1 flex flex-col min-w-0 min-h-screen">
            
            {/* Top Workspace Header */}
            <header className="sticky top-0 z-20 bg-[#FAFAF9]/90 backdrop-blur-md border-b border-zinc-200/80 px-6 py-3 flex items-center justify-between">
              
              {/* Breadcrumb / Workspace Name */}
              <div className="flex items-center gap-2 text-xs">
                <button 
                  onClick={() => setActivePage('home')}
                  className="font-semibold text-zinc-400 hover:text-orange-600 transition"
                >
                  Home
                </button>
                <span className="text-zinc-300">/</span>
                <span className="font-semibold text-zinc-400">Workspace</span>
                <span className="text-zinc-300">/</span>
                <span className="font-bold text-zinc-800 capitalize">
                  {activePage === 'playground' ? 'Voice Studio' : activePage}
                </span>
              </div>

              {/* Top Right Controls */}
              <div className="flex items-center gap-3">
                
                {/* Back to Home Link */}
                <button
                  type="button"
                  onClick={() => setActivePage('home')}
                  className="hidden sm:inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-semibold text-zinc-600 hover:text-zinc-950 hover:bg-zinc-100 transition"
                >
                  <span>Landing Page</span>
                  <ArrowUpRight className="w-3.5 h-3.5 text-zinc-400" />
                </button>

                {/* Server Online Pulse Dot */}
                <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-zinc-100 border border-zinc-200 text-[11px] font-medium text-zinc-600">
                  <span className={`w-2 h-2 rounded-full ${isServerOnline ? 'bg-emerald-500 animate-pulse' : 'bg-amber-500'}`} />
                  <span>{isServerOnline ? '24 kHz Engine Online' : 'Connecting Engine...'}</span>
                </div>

                {/* Credits Pill */}
                <div 
                  onClick={() => setIsTopupOpen(true)}
                  className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-orange-50 border border-orange-200 text-orange-900 text-xs font-bold cursor-pointer hover:bg-orange-100/80 transition shadow-2xs"
                >
                  <Zap className="w-3.5 h-3.5 fill-orange-600 text-orange-600" />
                  <span>{credits.toLocaleString()} credits</span>
                </div>

                {/* Upgrade Button */}
                <button
                  type="button"
                  onClick={() => setIsTopupOpen(true)}
                  className="px-4 py-1.5 rounded-xl text-xs font-bold btn-modern-primary shadow-xs transition"
                >
                  Upgrade
                </button>

                {/* Auth / Account Button */}
                {currentUser ? (
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="hidden md:flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-zinc-100 hover:bg-zinc-200 text-zinc-700 transition"
                  >
                    <span>Sign Out</span>
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={() => { setAuthMode('login'); setIsAuthOpen(true); }}
                    className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl text-xs font-bold bg-orange-600 hover:bg-orange-700 text-white shadow-xs transition"
                  >
                    <LogIn className="w-3.5 h-3.5" />
                    <span>Sign In</span>
                  </button>
                )}

              </div>

            </header>

            {/* Dynamic Workspace Views */}
            <main className="flex-1 pb-16">
              
              {/* Playground Studio */}
              {activePage === 'playground' && (
                <Studio
                  selectedVoice={selectedVoice}
                  setSelectedVoice={setSelectedVoice}
                  onOpenVoicesPage={() => setActivePage('voices')}
                  currentUser={currentUser}
                  onOpenAuth={() => { setAuthMode('login'); setIsAuthOpen(true); }}
                  onCreditsUpdate={handleCreditsUpdate}
                  onOpenTopup={() => setIsTopupOpen(true)}
                />
              )}

              {/* Models Specification */}
              {activePage === 'models' && <ModelsPage setActivePage={setActivePage} />}

              {/* Voices Catalog */}
              {activePage === 'voices' && (
                <VoicesPage
                  selectedVoice={selectedVoice}
                  setSelectedVoice={setSelectedVoice}
                  setActivePage={setActivePage}
                />
              )}

              {/* Usage & Logs */}
              {activePage === 'usage' && (
                <div className="max-w-6xl mx-auto px-4 sm:px-8 py-8">
                  <DeveloperPortal
                    credits={credits}
                    onOpenTopup={() => setIsTopupOpen(true)}
                    initialTab="logs"
                    currentUser={currentUser}
                    onOpenAuth={() => { setAuthMode('login'); setIsAuthOpen(true); }}
                  />
                </div>
              )}

              {/* API Keys */}
              {activePage === 'apikeys' && (
                <div className="max-w-6xl mx-auto px-4 sm:px-8 py-8">
                  <DeveloperPortal
                    credits={credits}
                    onOpenTopup={() => setIsTopupOpen(true)}
                    initialTab="apikeys"
                    currentUser={currentUser}
                    onOpenAuth={() => { setAuthMode('login'); setIsAuthOpen(true); }}
                  />
                </div>
              )}

              {/* Developers / Docs */}
              {activePage === 'docs' && (
                <div className="max-w-6xl mx-auto px-4 sm:px-8 py-8">
                  <DeveloperPortal
                    credits={credits}
                    onOpenTopup={() => setIsTopupOpen(true)}
                    initialTab="overview"
                    currentUser={currentUser}
                    onOpenAuth={() => { setAuthMode('login'); setIsAuthOpen(true); }}
                  />
                </div>
              )}

              {/* Admin Dashboard */}
              {activePage === 'admin' && (
                <AdminDashboard
                  currentUser={currentUser}
                  onOpenAuth={() => { setAuthMode('login'); setIsAuthOpen(true); }}
                />
              )}

              {/* Settings Tab */}
              {activePage === 'settings' && (
                <div className="max-w-4xl mx-auto px-4 sm:px-8 py-8">
                  <div className="mb-6">
                    <h1 className="text-2xl font-black text-zinc-950">Platform Settings</h1>
                    <p className="text-xs text-zinc-500">Configure neural acoustic vocoder, latency targets and API routing.</p>
                  </div>

                  <div className="space-y-4">
                    <div className="p-5 rounded-2xl bg-white border border-zinc-200/90 shadow-2xs">
                      <h3 className="text-sm font-bold text-zinc-900 mb-1">Acoustic Engine Rate</h3>
                      <p className="text-xs text-zinc-500 mb-3">Parshv iSTFTNet vocoder output frequency.</p>
                      <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-orange-50 border border-orange-200 text-orange-900 text-xs font-bold">
                        <span>24,000 Hz (Studio HD Mono)</span>
                      </div>
                    </div>

                    <div className="p-5 rounded-2xl bg-white border border-zinc-200/90 shadow-2xs">
                      <h3 className="text-sm font-bold text-zinc-900 mb-1">Universal Speech API Compatibility</h3>
                      <p className="text-xs text-zinc-500 mb-3">Accepts standard `api-subscription-key` header and `inputs`/`target_language_code` payload for easy enterprise integration.</p>
                      <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs font-bold">
                        <span className="w-2 h-2 rounded-full bg-emerald-500" />
                        <span>Enabled</span>
                      </div>
                    </div>

                    <div className="p-5 rounded-2xl bg-white border border-zinc-200/90 shadow-2xs">
                      <h3 className="text-sm font-bold text-zinc-900 mb-1">Local Model Checkpoint</h3>
                      <p className="text-xs text-zinc-500 mb-3">Parshv acoustic checkpoint path on disk.</p>
                      <code className="text-xs bg-zinc-100 text-zinc-800 px-3 py-1.5 rounded-lg font-mono">
                        models/parshv_voice_model.pth (315.8 MB, 81.81M Params)
                      </code>
                    </div>
                  </div>
                </div>
              )}

            </main>

            {/* Clean Light Footer */}
            <footer className="mt-auto py-5 px-6 bg-white/70 border-t border-zinc-200/80 text-xs text-zinc-500 flex flex-col sm:flex-row items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <span className="font-extrabold text-zinc-950">Parshv<span className="text-orange-600">AI</span></span>
                <span>·</span>
                <span>Indic 24 kHz Neural Voice Platform</span>
              </div>
              <div>
                © 2026 Parshv AI. Built for India.
              </div>
            </footer>

          </div>
        </div>
      )}

      {/* Quota Request Modal */}
      <TopupModal
        isOpen={isTopupOpen}
        onClose={() => setIsTopupOpen(false)}
        onTopupSuccess={handleTopupSuccess}
        currentUser={currentUser}
      />

      {/* Authentication Modal */}
      <AuthModal
        isOpen={isAuthOpen}
        onClose={() => setIsAuthOpen(false)}
        onAuthSuccess={handleAuthSuccess}
        initialMode={authMode}
      />

    </div>
  )
}
