"use client"

import { ChartLine, House, ShieldCheck, Syringe, UserRound } from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"

import { DemoChip } from "@/components/demo-chip"
import { NotificationBell } from "@/components/notification-bell"
import { ProfileMenu } from "@/components/profile-menu"

// Hỏi đáp không phải trang: máy tính mở bằng bong bóng nổi (chat-bubble.tsx), điện thoại mở bằng nút giữa thanh dưới (bottom-nav.tsx).
export const NAV = [
  { href: "/", label: "Trang chủ", icon: House },
  { href: "/vaccines", label: "Tiêm chủng", icon: Syringe },
  { href: "/growth", label: "Tăng trưởng", icon: ChartLine },
  { href: "/profile", label: "Hồ sơ", icon: UserRound },
]

export function Header() {
  const pathname = usePathname()

  return (
    <header className="border-b bg-card md:sticky md:top-0 md:z-30">
      <div className="mx-auto flex w-full max-w-4xl flex-col gap-2 px-4 py-2 md:px-6">
        <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-1.5">
          <div className="flex justify-start">
            <DemoChip />
          </div>
          <Link
            href="/"
            aria-label="PediSafe, về trang chủ"
            className="flex items-center gap-1.5 rounded-lg px-1 font-heading text-lg font-bold text-primary focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none sm:text-xl"
          >
            <ShieldCheck className="size-6 sm:size-7" aria-hidden="true" />
            PediSafe
          </Link>
          <div className="flex items-center justify-end gap-1.5">
            <NotificationBell />
            <ProfileMenu />
          </div>
        </div>
        <nav aria-label="Điều hướng chính" className="hidden justify-center gap-1 md:flex">
          {NAV.map(({ href, label, icon: Icon }) => (
            <Link
              key={href}
              href={href}
              aria-current={pathname === href ? "page" : undefined}
              className="flex min-h-11 items-center gap-2 rounded-xl px-5 text-base font-medium whitespace-nowrap text-muted-foreground hover:bg-muted focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none aria-[current=page]:bg-secondary aria-[current=page]:font-semibold aria-[current=page]:text-primary"
            >
              <Icon className="size-5" aria-hidden="true" />
              {label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  )
}
