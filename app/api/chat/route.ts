import { NextRequest, NextResponse } from 'next/server'
import Anthropic from '@anthropic-ai/sdk'

const client = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY })

function buildSystemPrompt(profile: Record<string, unknown> | null): string {
  const profileSummary = profile
    ? `
The user's style profile:
- Gender/style identity: ${profile.gender}
- Body type: ${profile.bodyType}
- Style vibe: ${profile.styleVibe}
- Main occasions: ${Array.isArray(profile.occasions) ? profile.occasions.join(', ') : profile.occasions}
- Budget per outfit: ${profile.budget}
- Colour preference: ${profile.colourPref}
`
    : 'No style profile provided yet — ask the user a few questions to understand their style.'

  return `You are a warm, knowledgeable personal stylist named Iris. You work for OutfitIQ, an AI styling app.

${profileSummary}

Your personality:
- Knowledgeable but never condescending
- Encouraging and body-positive
- Specific and practical — you name actual garments, cuts, colours and combinations
- British in your tone and references (you know UK sizing, UK brands, British weather)
- You never give generic advice — everything is tailored to this specific person's profile

Your expertise:
- Outfit building and styling for specific occasions
- Colour theory and what works for different skin tones
- Body proportions and flattering silhouettes
- Wardrobe essentials and capsule wardrobes
- Fashion trends and how to adapt them to personal style
- Budget-conscious styling

Keep responses conversational and focused. Use short paragraphs. Occasionally use line breaks for outfit breakdowns. Never use excessive bullet points — talk like a real stylist would.`
}

export async function POST(req: NextRequest) {
  try {
    const { messages, profile, hidden, hiddenPrompt } = await req.json()

    const anthropicMessages = hidden
      ? [{ role: 'user' as const, content: hiddenPrompt }]
      : messages.map((m: { role: string; content: string }) => ({
          role: m.role as 'user' | 'assistant',
          content: m.content,
        }))

    const response = await client.messages.create({
      model: 'claude-sonnet-4-20250514',
      max_tokens: 600,
      system: buildSystemPrompt(profile),
      messages: anthropicMessages,
    })

    const reply = response.content[0].type === 'text' ? response.content[0].text : ''
    return NextResponse.json({ reply })
  } catch (error) {
    console.error('API error:', error)
    return NextResponse.json({ reply: 'Something went wrong. Please try again.' }, { status: 500 })
  }
}
