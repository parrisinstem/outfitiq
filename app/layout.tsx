import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'OutfitIQ — Your Personal AI Stylist',
  description: 'AI-powered fashion advice tailored to you',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
