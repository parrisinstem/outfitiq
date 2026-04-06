'use client'
import { useState, useEffect, useRef } from 'react'
import type { StyleProfile } from '@/lib/types'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

const SUGGESTED = [
  'What should I wear to a smart casual dinner?',
  'How do I style wide leg trousers?',
  'What are the key pieces I need this season?',
  'Help me build a capsule wardrobe',
]

export default function StylistPage() {
  const [profile, setProfile] = useState<StyleProfile | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const saved = sessionStorage.getItem('styleProfile')
    if (saved) setProfile(JSON.parse(saved))
  }, [])

  useEffect(() => {
    if (profile && messages.length === 0) {
      // Send a welcome message from the AI on load
      sendMessage('Hello! Give me a warm welcome and brief intro to what you can help me with.', true)
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [profile])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  async function sendMessage(text: string, hidden = false) {
    if (!text.trim()) return

    const userMsg: Message = { role: 'user', content: text }
    const newMessages = hidden ? messages : [...messages, userMsg]
    if (!hidden) setMessages(newMessages)
    setInput('')
    setLoading(true)

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: newMessages, profile, hidden, hiddenPrompt: hidden ? text : undefined }),
      })
      const data = await res.json()
      setMessages(prev => [...(hidden ? prev : prev), { role: 'assistant', content: data.reply }])
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, something went wrong. Please try again.' }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen bg-cream flex flex-col">
      {/* Header */}
      <header className="flex items-center justify-between px-6 py-4 border-b border-charcoal/10">
        <span className="font-display text-xl text-charcoal">OutfitIQ</span>
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-sage animate-pulse" />
          <span className="text-xs tracking-widest uppercase text-charcoal/50">Your Stylist is Online</span>
        </div>
      </header>

      {/* Chat messages */}
      <div className="flex-1 overflow-y-auto px-4 py-6 max-w-2xl w-full mx-auto space-y-4">
        {messages.map((msg, i) => (
          <div key={i} className={`fade-up flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'assistant' && (
              <div className="w-8 h-8 rounded-full bg-gold flex items-center justify-center text-cream text-xs font-display mr-3 mt-1 shrink-0">
                AI
              </div>
            )}
            <div
              className={`max-w-sm px-4 py-3 text-sm leading-relaxed
                ${msg.role === 'user'
                  ? 'bg-charcoal text-cream'
                  : 'bg-white text-charcoal border border-charcoal/10'
                }`}
            >
              {msg.content}
            </div>
          </div>
        ))}

        {/* Typing indicator */}
        {loading && (
          <div className="flex justify-start fade-up">
            <div className="w-8 h-8 rounded-full bg-gold flex items-center justify-center text-cream text-xs font-display mr-3 shrink-0">
              AI
            </div>
            <div className="bg-white border border-charcoal/10 px-4 py-3 flex gap-1 items-center">
              <span className="dot w-1.5 h-1.5 rounded-full bg-charcoal/40 inline-block" />
              <span className="dot w-1.5 h-1.5 rounded-full bg-charcoal/40 inline-block" />
              <span className="dot w-1.5 h-1.5 rounded-full bg-charcoal/40 inline-block" />
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Suggested prompts */}
      {messages.length <= 1 && !loading && (
        <div className="px-4 pb-2 max-w-2xl w-full mx-auto">
          <p className="text-xs text-charcoal/40 uppercase tracking-widest mb-2">Try asking...</p>
          <div className="flex flex-wrap gap-2">
            {SUGGESTED.map(s => (
              <button
                key={s}
                onClick={() => sendMessage(s)}
                className="text-xs border border-charcoal/20 px-3 py-1.5 hover:border-charcoal hover:bg-charcoal hover:text-cream transition-all duration-200"
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input */}
      <div className="border-t border-charcoal/10 px-4 py-4 max-w-2xl w-full mx-auto">
        <div className="flex gap-3">
          <input
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && !e.shiftKey && sendMessage(input)}
            placeholder="Ask your stylist anything..."
            className="flex-1 bg-white border border-charcoal/20 px-4 py-3 text-sm text-charcoal placeholder:text-charcoal/30 focus:outline-none focus:border-charcoal"
          />
          <button
            onClick={() => sendMessage(input)}
            disabled={!input.trim() || loading}
            className="bg-charcoal text-cream px-6 py-3 text-sm tracking-widest uppercase disabled:opacity-30 hover:bg-gold transition-all duration-200"
          >
            Send
          </button>
        </div>
      </div>
    </main>
  )
}
