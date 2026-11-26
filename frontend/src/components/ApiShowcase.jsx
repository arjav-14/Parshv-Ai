import React, { useState } from 'react'
import { Terminal, Copy, Check, ExternalLink } from 'lucide-react'

export default function ApiShowcase() {
  const [copied, setCopied] = useState(false)

  const curlCode = `curl -X POST "http://localhost:8000/v1/tts/synthesize" \\
  -H "Content-Type: application/json" \\
  -d '{
    "text": "नमस्ते! पारश्व एआई में आपका स्वागत है।",
    "voice": "diya",
    "language": "hi",
    "speed": 1.0
  }' \\
  --output parshv_output.wav`

  function handleCopy() {
    navigator.clipboard.writeText(curlCode)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <section id="api" className="py-12 px-6 border-t border-[#262636] bg-[#0c0c14]">
      <div className="max-w-7xl mx-auto">
        
        <div className="flex flex-col md:flex-row md:items-end justify-between mb-8 gap-4">
          <div>
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider text-amber-400 bg-amber-500/10 border border-amber-500/20 mb-2">
              <Terminal className="w-3.5 h-3.5" />
              Developer First
            </div>
            <h2 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              Simple REST & Streaming APIs
            </h2>
            <p className="text-zinc-400 text-sm mt-1 max-w-xl">
              Integrate 24 kHz speech synthesis into your apps, telephony bots, and backend workflows in less than 5 minutes.
            </p>
          </div>

          <a
            href="/docs"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold text-amber-400 bg-amber-500/10 hover:bg-amber-500/20 border border-amber-500/30 transition self-start md:self-auto"
          >
            Interactive Swagger Docs (/docs)
            <ExternalLink className="w-3.5 h-3.5" />
          </a>
        </div>

        {/* Code block card */}
        <div className="rounded-xl overflow-hidden border border-[#262636] bg-[#0a0a0f] shadow-2xl">
          <div className="flex items-center justify-between px-4 py-3 bg-[#161622] border-b border-[#262636]">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-red-500/80"></div>
              <div className="w-3 h-3 rounded-full bg-yellow-500/80"></div>
              <div className="w-3 h-3 rounded-full bg-green-500/80"></div>
              <span className="ml-2 font-mono text-xs text-zinc-400">cURL REST Example</span>
            </div>
            <button
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-medium text-zinc-300 hover:text-white bg-[#262636] hover:bg-zinc-700 transition"
            >
              {copied ? (
                <>
                  <Check className="w-3.5 h-3.5 text-emerald-400" />
                  <span className="text-emerald-400">Copied!</span>
                </>
              ) : (
                <>
                  <Copy className="w-3.5 h-3.5" />
                  <span>Copy</span>
                </>
              )}
            </button>
          </div>

          <div className="p-4 overflow-x-auto font-mono text-xs text-zinc-300 leading-relaxed">
            <pre>{curlCode}</pre>
          </div>
        </div>

      </div>
    </section>
  )
}

