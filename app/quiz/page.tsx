'use client'
import { useState } from 'react'
import { useRouter } from 'next/navigation'
import type { StyleProfile } from '@/lib/types'

const STEPS = [
  {
    key: 'gender',
    question: 'How do you identify your style?',
    options: ['Womenswear', 'Menswear', 'Gender-fluid / Both'],
  },
  {
    key: 'bodyType',
    question: 'How would you describe your body shape?',
    options: ['Petite', 'Tall & slim', 'Curvy', 'Athletic', 'Plus size', 'Average / varied'],
  },
  {
    key: 'styleVibe',
    question: 'What best describes your style vibe?',
    options: ['Classic & timeless', 'Streetwear & casual', 'Minimalist', 'Bold & maximalist', 'Boho & relaxed', 'Smart & professional'],
  },
  {
    key: 'occasions',
    question: 'What do you mainly dress for?',
    multi: true,
    options: ['Everyday casual', 'Work / office', 'Nights out', 'Special occasions', 'Gym / activewear', 'Travel'],
  },
  {
    key: 'budget',
    question: "What's your typical budget per outfit?",
    options: ['Under £50', '£50–£150', '£150–£300', '£300+'],
  },
  {
    key: 'colourPref',
    question: 'How do you feel about colour?',
    options: ['Neutrals only', 'Mostly neutrals, occasional pops', 'Love colour and pattern', 'Monochrome / all black'],
  },
]

export default function QuizPage() {
  const router = useRouter()
  const [step, setStep] = useState(0)
  const [profile, setProfile] = useState<Partial<StyleProfile>>({})

  const current = STEPS[step]
  const isMulti = 'multi' in current && current.multi
  const selected = profile[current.key as keyof StyleProfile]

  function toggle(option: string) {
    if (isMulti) {
      const arr = (selected as string[] | undefined) ?? []
      setProfile({ ...profile, [current.key]: arr.includes(option) ? arr.filter(o => o !== option) : [...arr, option] })
    } else {
      setProfile({ ...profile, [current.key]: option })
    }
  }

  function isSelected(option: string) {
    return isMulti ? ((selected as string[]) ?? []).includes(option) : selected === option
  }

  function next() {
    if (step < STEPS.length - 1) { setStep(step + 1) } 
    else {
      // Save profile to sessionStorage and go to stylist
      sessionStorage.setItem('styleProfile', JSON.stringify(profile))
      router.push('/stylist')
    }
  }

  const canAdvance = isMulti ? ((selected as string[]) ?? []).length > 0 : !!selected
  const progress = ((step + 1) / STEPS.length) * 100

  return (
    <main className="min-h-screen bg-cream flex flex-col">
      {/* Progress bar */}
      <div className="h-0.5 bg-charcoal/10">
        <div className="h-full bg-gold transition-all duration-500" style={{ width: `${progress}%` }} />
      </div>

      <div className="flex-1 flex flex-col items-center justify-center px-6 py-12">
        {/* Step counter */}
        <p className="text-xs tracking-[0.3em] uppercase text-charcoal/40 mb-8">
          {step + 1} of {STEPS.length}
        </p>

        {/* Question */}
        <h2 className="font-display text-3xl md:text-4xl text-charcoal text-center mb-10 max-w-lg">
          {current.question}
        </h2>

        {/* Options */}
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3 max-w-xl w-full mb-10">
          {current.options.map((opt) => (
            <button
              key={opt}
              onClick={() => toggle(opt)}
              className={`px-4 py-3 text-sm border transition-all duration-200 text-left
                ${isSelected(opt)
                  ? 'bg-charcoal text-cream border-charcoal'
                  : 'bg-transparent text-charcoal border-charcoal/30 hover:border-charcoal'
                }`}
            >
              {opt}
            </button>
          ))}
        </div>

        {/* Next button */}
        <button
          onClick={next}
          disabled={!canAdvance}
          className="bg-charcoal text-cream px-10 py-3 text-sm tracking-widest uppercase disabled:opacity-30 hover:bg-gold transition-all duration-300"
        >
          {step === STEPS.length - 1 ? 'Meet My Stylist →' : 'Next →'}
        </button>
      </div>
    </main>
  )
}
