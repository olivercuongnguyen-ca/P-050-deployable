"use client"

import { ChartLine, MessageCircle, Ruler, Syringe } from "lucide-react"
import Link from "next/link"

import { useApp } from "@/components/app-provider"
import { useChat } from "@/components/chat/chat-provider"
import { formatAgeFull, formatKg, sexLabel, shortName } from "@/lib/format"
import { useGrowth, useVaccines } from "@/lib/hooks"

/** Thẻ "Hồ sơ Bé X" + 4 lối tắt (mock M1). Chỉ trên điện thoại: máy tính đã có thanh điều hướng trên cùng. */
export function QuickActions() {
  const { child, today } = useApp()
  const { setOpen } = useChat()
  const vaccines = useVaccines()
  const growth = useGrowth()
  if (!child || !today) return null
  const attention = vaccines.data?.filter((v) => v.status === "overdue" || v.status === "due_soon").length ?? 0
  const weight = growth.data?.points.at(-1)

  const tile = "group flex flex-col items-center gap-1.5 text-center focus-visible:outline-none"
  const icon = (cls: string, node: React.ReactNode, dot?: number) => (
    <span className={`relative grid size-12 place-items-center rounded-2xl group-focus-visible:ring-3 group-focus-visible:ring-ring/50 ${cls}`}>
      {node}
      {dot ? (
        <span className="absolute -top-1 -right-1 grid size-5 place-items-center rounded-full border-2 border-card bg-warning text-xs font-bold text-white">{dot}</span>
      ) : null}
    </span>
  )

  return (
    <section aria-label="Lối tắt" className="-mt-14 rounded-2xl border bg-card p-4 shadow-sm md:hidden">
      <div className="mb-3 flex items-start justify-between gap-2">
        <div>
          <p className="font-heading font-bold">Hồ sơ {shortName(child.name)}</p>
          <p className="text-sm text-muted-foreground">
            {sexLabel(child.sex)} · {formatAgeFull(child.birth_date, today)}
            {weight ? ` · ${formatKg(weight.weight_kg)} kg` : ""}
          </p>
        </div>
        <Link href="/profile" className="flex min-h-11 items-center text-sm font-bold text-primary">
          Hồ sơ ›
        </Link>
      </div>
      <div className="grid grid-cols-4 gap-2">
        <button type="button" onClick={() => setOpen(true)} className={tile}>
          {icon("bg-secondary text-primary", <MessageCircle className="size-6" aria-hidden="true" />)}
          <span className="text-xs leading-tight font-semibold">Hỏi AI</span>
        </button>
        <Link href="/vaccines" className={tile}>
          {icon("bg-warning-soft text-warning", <Syringe className="size-6" aria-hidden="true" />, attention)}
          <span className="text-xs leading-tight font-semibold">Tiêm chủng</span>
        </Link>
        <Link href="/growth" className={tile}>
          {icon("bg-info-soft text-info", <ChartLine className="size-6" aria-hidden="true" />)}
          <span className="text-xs leading-tight font-semibold">Tăng trưởng</span>
        </Link>
        <Link href="/indices" className={tile}>
          {icon("bg-success-soft text-success", <Ruler className="size-6" aria-hidden="true" />)}
          <span className="text-xs leading-tight font-semibold">Thêm chỉ số</span>
        </Link>
      </div>
    </section>
  )
}
