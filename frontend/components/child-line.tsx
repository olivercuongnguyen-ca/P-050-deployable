"use client"

import { useApp } from "@/components/app-provider"
import { formatAgeFull, sexLabel, shortName } from "@/lib/format"

/** Dòng nhắc đang xem bé nào: "Bé An · nữ · 1 tháng 25 ngày". */
export function ChildLine() {
  const { child, today } = useApp()
  if (!child || !today) return <span className="invisible">.</span>
  return (
    <span>
      <span className="font-medium text-foreground">{shortName(child.name)}</span> · {sexLabel(child.sex)} · {formatAgeFull(child.birth_date, today)}
    </span>
  )
}
