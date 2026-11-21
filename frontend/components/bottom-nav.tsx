"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"

import { NAV } from "@/components/header"

export function BottomNav() {
  const pathname = usePathname()
  return (
    <nav aria-label="Điều hướng chính" className="fixed inset-x-0 bottom-0 z-40 grid h-[4.5rem] grid-cols-3 border-t bg-card pb-1 md:hidden">
      {NAV.map(({ href, label, icon: Icon }) => {
        const active = pathname === href
        return (
          <Link
            key={href}
            href={href}
            aria-current={active ? "page" : undefined}
            className="group relative flex flex-col items-center justify-center gap-1.5 px-1 text-sm leading-none font-medium whitespace-nowrap text-muted-foreground focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none aria-[current=page]:text-primary"
          >
            <span aria-hidden="true" className="absolute top-0 h-1 w-10 rounded-b-full bg-transparent group-aria-[current=page]:bg-primary" />
            <Icon className="size-6" aria-hidden="true" />
            {label}
          </Link>
        )
      })}
    </nav>
  )
}
