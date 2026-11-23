"use client"

import { CircleCheck, Clock, Info, TriangleAlert } from "lucide-react"
import Link from "next/link"

import { useApp } from "@/components/app-provider"
import { Skeleton } from "@/components/ui/skeleton"
import { shortName } from "@/lib/format"
import { growthVerdict } from "@/lib/growth-text"
import { useGrowth, useVaccines } from "@/lib/hooks"
import { nextActions } from "@/lib/next-action"

type Item = { tone: "danger" | "warning" | "info" | "success"; title: string; text: string; href: string }

const DOT = {
  danger: { Icon: TriangleAlert, cls: "text-destructive" },
  warning: { Icon: Clock, cls: "text-warning" },
  info: { Icon: Info, cls: "text-info" },
  success: { Icon: CircleCheck, cls: "text-success" },
} as const

/** "Cần chú ý · N mục": gom việc cần làm về tiêm chủng và cảnh báo tăng trưởng ở một chỗ. */
export function NextActionCard() {
  const { child } = useApp()
  const vaccines = useVaccines()
  const growth = useGrowth()
  const error = vaccines.error ?? growth.error

  let items: Item[] = []
  if (vaccines.data && growth.data && child) {
    items = nextActions(vaccines.data, shortName(child.name)).map((a) => ({ ...a, href: "/vaccines" }))
    const g = growthVerdict(growth.data)
    if (g.tone === "warning" || g.tone === "danger") {
      items.push({ tone: g.tone === "danger" ? "danger" : "warning", title: `Cân nặng: ${g.headline}`, text: g.lines[0], href: "/growth" })
    }
  }
  const attention = items.filter((i) => i.tone === "danger" || i.tone === "warning")
  const worst = attention.some((i) => i.tone === "danger") ? "danger" : attention.length ? "warning" : "ok"
  const box = { danger: "border-destructive/50 bg-destructive/5", warning: "border-warning/40 bg-warning-soft", ok: "border-success/40 bg-success-soft" }[worst]
  const badge = {
    danger: "bg-destructive text-white",
    warning: "bg-warning text-white",
    ok: "bg-success text-white",
  }[worst]

  return (
    <section aria-label="Cần chú ý" className="flex flex-col gap-3">
      {error && (
        <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
          {error}
        </p>
      )}
      {!items.length && !error && <Skeleton className="h-28 w-full" aria-busy="true" />}
      {items.length > 0 && (
        <div className={`flex flex-col gap-3 rounded-2xl border-2 p-4 ${box}`}>
          <div className="flex items-center justify-between gap-2">
            <span className={`rounded-full px-3 py-1 text-sm font-bold ${badge}`}>
              {attention.length ? `Cần chú ý · ${attention.length} mục` : "Mọi thứ đang ổn"}
            </span>
            <Link href={items[0].href} className="flex min-h-11 items-center text-sm font-semibold text-primary underline-offset-4 hover:underline">
              Xem chi tiết ›
            </Link>
          </div>
          <ul className="flex flex-col gap-2.5">
            {items.map((i) => {
              const { Icon, cls } = DOT[i.tone]
              return (
                <li key={i.title} role={i.tone === "danger" ? "alert" : undefined} className="flex gap-2.5">
                  <Icon className={`mt-0.5 size-5 shrink-0 ${cls}`} aria-hidden="true" />
                  <span>
                    <span className="font-semibold">{i.title}.</span> <span className="text-base">{i.text}</span>
                  </span>
                </li>
              )
            })}
          </ul>
        </div>
      )}
    </section>
  )
}
