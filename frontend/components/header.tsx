"use client"

import { ChartLine, MessageCircle, ShieldCheck } from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"

import { useApp } from "@/components/app-provider"
import { NotificationBell } from "@/components/notification-bell"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"

export const NAV = [
  { href: "/", label: "Theo dõi", icon: ChartLine },
  { href: "/chat", label: "Hỏi đáp", icon: MessageCircle },
]

export function Header() {
  const { children, child, setChildId, today, setToday } = useApp()
  const pathname = usePathname()

  return (
    <header className="border-b bg-card">
      <div className="mx-auto flex w-full max-w-5xl flex-col gap-3 px-4 py-3 md:px-6">
        <div className="flex items-center justify-between gap-3">
          <Link href="/" className="flex items-center gap-2 font-heading text-xl font-bold text-primary">
            <ShieldCheck className="size-7" aria-hidden="true" />
            PediSafe
          </Link>
          <nav aria-label="Điều hướng chính" className="hidden gap-1 md:flex">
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
          <NotificationBell />
        </div>

        <div className="grid grid-cols-[minmax(0,1fr)_10.5rem] items-end gap-3 md:max-w-xl">
          <div className="flex min-w-0 flex-col gap-1.5">
            <Label htmlFor="child-select">Bé đang xem</Label>
            <Select value={child ? String(child.id) : undefined} onValueChange={(v) => setChildId(Number(v))}>
              <SelectTrigger id="child-select" className="w-full" aria-label="Chọn bé">
                <SelectValue placeholder="Đang tải…" />
              </SelectTrigger>
              <SelectContent>
                {children.map((c) => (
                  <SelectItem key={c.id} value={String(c.id)}>
                    {c.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="demo-date">Ngày demo</Label>
            <Input id="demo-date" type="date" value={today} onChange={(e) => setToday(e.target.value)} className="w-full" />
          </div>
        </div>
      </div>
    </header>
  )
}
