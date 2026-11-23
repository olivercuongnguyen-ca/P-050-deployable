import type { Metadata, Viewport } from "next"
import { Be_Vietnam_Pro, Noto_Sans } from "next/font/google"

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
        {children}
      </body>
    </html>
  )
}
