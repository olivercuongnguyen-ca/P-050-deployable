"use client"

import { ChartLine, House, ShieldCheck, Syringe } from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"

import { ChildPills } from "@/components/child-pills"
import { DemoChip } from "@/components/demo-chip"
import { NotificationBell } from "@/components/notification-bell"

// Hỏi đáp không còn là mục điều hướng: mở bằng bong bóng nổi (components/chat/chat-bubble.tsx).
export const NAV = [
  { href: "/", label: "Trang chủ", icon: House },
  { href: "/vaccines", label: "Tiêm chủng", icon: Syringe },
  { href: "/growth", label: "Tăng trưởng", icon: ChartLine },
]

export function Header() {
  const pathname = usePathname()

  return (
    <header className="border-b bg-card">
      <div className="mx-auto flex w-full max-w-5xl flex-col gap-3 px-4 py-3 md:px-6">
        <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-2">
          <div className="flex justify-start">
            <DemoChip />
          </div>
          <Link
            href="/"
            aria-label="PediSafe, về trang chủ"
            className="flex items-center gap-2 rounded-lg px-2 font-heading text-xl font-bold text-primary focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
          >
            <ShieldCheck className="size-7" aria-hidden="true" />
            PediSafe
          </Link>
          <div className="flex justify-end">
            <NotificationBell />
          </div>
        </div>
        <nav aria-label="Điều hướng chính" className="hidden justify-center gap-1 md:flex">
          {NAV.map(({ href, label, icon: Icon }) => (
            <Link
              key={href}
              href={href}
              aria-current={pathname === href ? "page" : undefined}
              className="flex h-11 items-center gap-2 rounded-lg px-5 font-medium text-muted-foreground hover:bg-muted aria-[current=page]:bg-secondary aria-[current=page]:text-primary"
            >
              <Icon className="size-5" aria-hidden="true" />
              {label}
            </Link>
          ))}
        </nav>
        <ChildPills />
      </div>
    </header>
  )
}
