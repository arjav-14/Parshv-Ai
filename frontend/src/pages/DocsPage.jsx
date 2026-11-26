import React, { useState } from 'react'
import { Terminal, Copy, Check, ExternalLink, Code2 } from 'lucide-react'

export default function DocsPage() {
  const [copiedCurl, setCopiedCurl] = useState(false)
  const [copiedPython, setCopiedPython] = useState(false)

  const curlCode = `curl -X POST "http://localhost:8000/v1/tts/synthesize" \\
  -H "Content-Type: application/json" \\
  -d '{
    "text": "नमस्ते! पारश्व एआई में आपका स्वागत है।",
    "voice": "diya",
    "language": "hi",
    "speed": 1.0
  }' \\
  --output speech.wav`

  const pythonCode = `import requests

url = "http://localhost:8000/v1/tts/synthesize"
payload = {
    "text": "नमस्ते! पारश्व एआई में आपका स्वागत है।",
    "voice": "diya",
    "language": "hi",
    "speed": 1.0
}

response = requests.post(url, json=payload)
with open("speech.wav", "wb") as f:
    f.write(response.content)

print(f"Latency: {response.headers.get('X-Inference-Latency-Ms')} ms")
print(f"RTF: {response.headers.get('X-Real-Time-Factor')}")`

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-12">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between mb-10 gap-4">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-amber-600">Developer Integration</span>
          <h1 className="text-3xl font-extrabold text-zinc-950 mt-1">REST & Streaming Speech APIs</h1>
          <p className="text-zinc-600 text-sm mt-2 max-w-xl">
            Integrate 24 kHz speech synthesis into your apps, telephony bots, and backend workflows in less than 5 minutes.
          </p>
        </div>

        <a
          href="/docs"
          target="_blank"
          rel="noreferrer"
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold text-amber-800 bg-amber-50 hover:bg-amber-100 border border-amber-300 transition shadow-2xs"
        >
          <span>Interactive Swagger UI (/docs)</span>
          <ExternalLink className="w-3.5 h-3.5" />
        </a>
      </div>

      {/* Code Blocks */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* cURL */}
        <div className="rounded-xl border border-zinc-200 bg-white overflow-hidden shadow-2xs">
          <div className="flex items-center justify-between px-4 py-3 bg-zinc-50 border-b border-zinc-200">
            <span className="text-xs font-mono font-bold text-zinc-700 flex items-center gap-1.5">
              <Terminal className="w-4 h-4 text-amber-600" />
              cURL (Bash / Terminal)
            </span>
            <button
              onClick={() => {
                navigator.clipboard.writeText(curlCode)
                setCopiedCurl(true)
                setTimeout(() => setCopiedCurl(false), 2000)
              }}
              className="text-xs font-medium text-zinc-600 hover:text-zinc-900 flex items-center gap-1"
            >
              {copiedCurl ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
              <span>{copiedCurl ? 'Copied' : 'Copy'}</span>
            </button>
          </div>
          <div className="p-4 bg-zinc-900 text-zinc-100 font-mono text-xs overflow-x-auto leading-relaxed">
            <pre>{curlCode}</pre>
          </div>
        </div>

        {/* Python */}
        <div className="rounded-xl border border-zinc-200 bg-white overflow-hidden shadow-2xs">
          <div className="flex items-center justify-between px-4 py-3 bg-zinc-50 border-b border-zinc-200">
            <span className="text-xs font-mono font-bold text-zinc-700 flex items-center gap-1.5">
              <Code2 className="w-4 h-4 text-amber-600" />
              Python (requests)
            </span>
            <button
              onClick={() => {
                navigator.clipboard.writeText(pythonCode)
                setCopiedPython(true)
                setTimeout(() => setCopiedPython(false), 2000)
              }}
              className="text-xs font-medium text-zinc-600 hover:text-zinc-900 flex items-center gap-1"
            >
              {copiedPython ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
              <span>{copiedPython ? 'Copied' : 'Copy'}</span>
            </button>
          </div>
          <div className="p-4 bg-zinc-900 text-zinc-100 font-mono text-xs overflow-x-auto leading-relaxed">
            <pre>{pythonCode}</pre>
          </div>
        </div>

      </div>
    </div>
  )
}
