# OutfitIQ — Your Personal AI Stylist

An AI-powered fashion styling app built with Next.js and Claude.

## Getting Started

### 1. Install dependencies
```bash
npm install
```

### 2. Add your API key
Open `.env.local` and replace `your_api_key_here` with your real Anthropic API key.
Get one free at: https://console.anthropic.com

### 3. Run the dev server
```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## Project Structure

```
outfitiq/
├── app/
│   ├── page.tsx          # Landing page
│   ├── quiz/page.tsx     # Style onboarding quiz
│   ├── stylist/page.tsx  # AI chat interface
│   └── api/chat/route.ts # Claude API endpoint
├── lib/
│   └── types.ts          # Shared TypeScript types
└── .env.local            # Your API key (never commit this)
```

## Roadmap
- [ ] Phase 2: Wardrobe upload & outfit builder
- [ ] Phase 3: Affiliate product recommendations (ASOS, Farfetch APIs)
- [ ] Phase 4: Subscription tier
