"use client"

import { ChartLine, House, MessageCircle, Phone, ShieldCheck, Syringe } from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"

import { ChildPills } from "@/components/child-pills"
import { DemoChip } from "@/components/demo-chip"
import { NotificationBell } from "@/components/notification-bell"

export const NAV = [
  { href: "/", label: "Trang chủ", icon: House },
  { href: "/vaccines", label: "Tiêm chủng", icon: Syringe },
  { href: "/growth", label: "Tăng trưởng", icon: ChartLine },
  { href: "/chat", label: "Hỏi đáp", icon: MessageCircle },
]

export function Header() {
  const pathname = usePathname()

  return (
    <header className="border-b bg-card">
      <div className="mx-auto flex w-full max-w-5xl flex-col gap-3 px-4 py-3 md:px-6">
        <div className="flex items-center justify-between gap-2">
          <Link href="/" className="flex items-center gap-2 font-heading text-xl font-bold text-primary">
            <ShieldCheck className="size-7" aria-hidden="true" />
            PediSafe
          </Link>
          <nav aria-label="Điều hướng chính" className="mx-4 hidden flex-1 gap-1 md:flex">
            {NAV.map(({ href, label, icon: Icon }) => (
              <Link
                key={href}
                href={href}
                aria-current={pathname === href ? "page" : undefined}
                className="flex h-11 items-center gap-2 rounded-lg px-4 font-medium text-muted-foreground hover:bg-muted aria-[current=page]:bg-secondary aria-[current=page]:text-primary"
              >
                <Icon className="size-5" aria-hidden="true" />
                {label}
              </Link>
            ))}
          </nav>
          <div className="flex items-center gap-2">
            <a
              href="tel:115"
              aria-label="Gọi cấp cứu 115"
              className="flex h-11 items-center gap-1.5 rounded-lg bg-destructive px-3 font-bold text-white focus-visible:ring-3 focus-visible:ring-destructive/40 focus-visible:outline-none"
            >
              <Phone className="size-4" aria-hidden="true" />
              <span className="hidden sm:inline">Cấp cứu </span>115
            </a>
            <DemoChip />
            <NotificationBell />
          </div>
        </div>
        <ChildPills />
      </div>
    </header>
  )
}
