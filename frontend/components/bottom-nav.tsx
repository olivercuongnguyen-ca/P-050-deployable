"use client"

import { MessageCircle } from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"

import { useChat } from "@/components/chat/chat-provider"
import { NAV } from "@/components/header"

/** Thanh điều hướng dưới (chỉ điện thoại): 2 mục | nút "Hỏi AI" nổi ở giữa | 2 mục. Máy tính dùng thanh trên + bong bóng chat. */
export function BottomNav() {
  const pathname = usePathname()
  const { setOpen } = useChat()
  const [a, b, c, d] = NAV

  const item = ({ href, label, icon: Icon }: (typeof NAV)[number]) => {
    const active = pathname === href
    return (
      <Link
        key={href}
        href={href}
        aria-current={active ? "page" : undefined}
        className="group relative flex min-h-14 flex-col items-center justify-center gap-1 px-0.5 text-xs leading-none font-medium whitespace-nowrap text-muted-foreground focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none aria-[current=page]:font-semibold aria-[current=page]:text-primary"
      >
        <span aria-hidden="true" className="absolute top-0 h-1 w-9 rounded-b-full bg-transparent group-aria-[current=page]:bg-primary" />
        <Icon className="size-6" aria-hidden="true" />
        {label}
      </Link>
    )
  }

  return (
    <nav aria-label="Điều hướng chính" className="fixed inset-x-0 bottom-0 z-40 border-t bg-card pb-[env(safe-area-inset-bottom)] md:hidden">
      <div className="grid grid-cols-5 items-end">
        {item(a)}
        {item(b)}
        <button
          type="button"
          onClick={() => setOpen(true)}
          aria-label="Mở hỏi đáp"
          className="relative -mt-5 flex min-h-14 flex-col items-center justify-end gap-1 text-xs font-semibold text-primary focus-visible:outline-none"
        >
          <span className="grid size-14 place-items-center rounded-full border-4 border-card bg-primary text-primary-foreground shadow-lg ring-2 ring-primary/30">
            <MessageCircle className="size-7" aria-hidden="true" />
          </span>
          Hỏi AI
        </button>
        {item(c)}
        {item(d)}
      </div>
    </nav>
  )
}
