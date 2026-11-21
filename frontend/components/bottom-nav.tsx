"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"

import { NAV } from "@/components/header"

export function BottomNav() {
  const pathname = usePathname()
  return (
    <nav
      aria-label="Điều hướng chính"
      className="fixed inset-x-0 bottom-0 z-40 grid h-16 grid-cols-2 border-t bg-card md:hidden"
    >
      {NAV.map(({ href, label, icon: Icon }) => (
        <Link
          key={href}
          href={href}
          aria-current={pathname === href ? "page" : undefined}
          className="flex flex-col items-center justify-center gap-0.5 text-sm font-medium text-muted-foreground aria-[current=page]:text-primary"
        >
          <Icon className="size-6" aria-hidden="true" />
          {label}
        </Link>
      ))}
    </nav>
  )
}
