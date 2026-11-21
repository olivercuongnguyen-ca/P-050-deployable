import type { Metadata, Viewport } from "next"
import { Be_Vietnam_Pro, Noto_Sans } from "next/font/google"

import { AppProvider } from "@/components/app-provider"
import { ChatBubble } from "@/components/chat/chat-bubble"
import { ChatProvider } from "@/components/chat/chat-provider"
import { Header } from "@/components/header"

import "./globals.css"

// Cả hai font phải có subset "vietnamese" (Geist mặc định không đủ dấu tiếng Việt).
const beVietnam = Be_Vietnam_Pro({
  variable: "--font-be-vietnam",
  subsets: ["latin", "vietnamese"],
  weight: ["500", "600", "700"],
})
const noto = Noto_Sans({
  variable: "--font-noto",
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600"],
})

export const metadata: Metadata = {
  title: "PediSafe — Theo dõi sức khỏe bé",
  description: "Theo dõi tăng trưởng, lịch tiêm chủng và hỏi đáp an toàn cho phụ huynh.",
}

export const viewport: Viewport = { width: "device-width", initialScale: 1 }

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="vi" className={`${beVietnam.variable} ${noto.variable} h-full antialiased`}>
      <body className="flex min-h-dvh flex-col">
        <a
          href="#main"
          className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:m-2 focus:rounded-lg focus:bg-primary focus:px-4 focus:py-2 focus:text-primary-foreground"
        >
          Bỏ qua tới nội dung
        </a>
        <AppProvider>
          <ChatProvider>
            <Header />
            <main id="main" className="mx-auto w-full max-w-4xl flex-1 px-4 py-6 pb-24 md:px-6 md:py-8">
              <div className="md:rounded-3xl md:border md:bg-card/70 md:p-8 md:shadow-sm">{children}</div>
            </main>
            <footer className="mx-auto w-full max-w-4xl px-4 pb-24 text-sm text-muted-foreground md:px-6 md:pb-8">
              PediSafe là công cụ tham khảo, không thay thế bác sĩ. Khi bé có dấu hiệu nguy hiểm, hãy gọi <a href="tel:115" className="font-semibold text-destructive underline underline-offset-4">115</a>.
            </footer>
            <ChatBubble />
          </ChatProvider>
        </AppProvider>
      </body>
    </html>
  )
}
