import Link from 'next/link'

export default function Home() {
  return (
    <main className="min-h-screen bg-cream flex flex-col">
      {/* Nav */}
      <nav className="flex items-center justify-between px-8 py-6">
        <span className="font-display text-2xl text-charcoal">OutfitIQ</span>
        <Link
          href="/quiz"
          className="text-sm font-medium tracking-widest uppercase border border-charcoal px-6 py-2 hover:bg-charcoal hover:text-cream transition-all duration-200"
        >
          Get Started
        </Link>
      </nav>

      {/* Hero */}
      <section className="flex-1 flex flex-col items-center justify-center text-center px-6 py-20">
        <p className="text-xs tracking-[0.3em] uppercase text-gold mb-6">AI-Powered Personal Styling</p>
        <h1 className="font-display text-6xl md:text-8xl text-charcoal leading-tight mb-6">
          Style that<br /><em>knows you.</em>
        </h1>
        <p className="text-lg text-charcoal/60 max-w-md mb-12 font-light">
          Get personalised fashion advice from an AI stylist that understands your body, taste, and lifestyle.
        </p>
        <Link
          href="/quiz"
          className="bg-charcoal text-cream px-10 py-4 text-sm tracking-widest uppercase hover:bg-gold transition-all duration-300"
        >
          Meet Your Stylist →
        </Link>
      </section>

      {/* Feature strip */}
      <section className="border-t border-charcoal/10 grid grid-cols-1 md:grid-cols-3 divide-y md:divide-y-0 md:divide-x divide-charcoal/10">
        {[
          { title: 'Personal Style Quiz', desc: 'Tell us about your taste, lifestyle and goals' },
          { title: 'AI Styling Advice',   desc: 'Get outfit ideas and styling tips in seconds' },
          { title: 'Shop the Look',       desc: 'Coming soon — real items matched to you' },
        ].map((f) => (
          <div key={f.title} className="px-10 py-8">
            <h3 className="font-display text-lg mb-2">{f.title}</h3>
            <p className="text-sm text-charcoal/60 font-light">{f.desc}</p>
          </div>
        ))}
      </section>
    </main>
  )
}
