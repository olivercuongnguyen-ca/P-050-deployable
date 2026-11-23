"use client"

import { BellRing, Inbox } from "lucide-react"
import { useState } from "react"

import { CaseCard } from "@/components/doctor/case-card"
import { Skeleton } from "@/components/ui/skeleton"
import { getCases } from "@/lib/api"
import { shortName } from "@/lib/format"
import type { CasesResponse } from "@/lib/types"
import { usePolling } from "@/lib/use-polling"

type Filter = "open" | "all" | "replied"
const FILTERS: { key: Filter; label: string }[] = [
  { key: "open", label: "Cần xử lý" },
  { key: "all", label: "Tất cả" },
  { key: "replied", label: "Đã trả lời" },
]

export function DoctorDashboard() {
  const [filter, setFilter] = useState<Filter>("open")
  const [fresh, setFresh] = useState<Set<number>>(new Set())
  const [banner, setBanner] = useState<string | null>(null)
  const [kept, setKept] = useState<Set<number>>(new Set()) // ca vừa trả lời: giữ lại trong "Cần xử lý" để bác sĩ thấy xác nhận

  const { data, error, updatedAt, reload } = usePolling<CasesResponse>(getCases, 4000, {
    onData: (prev, next) => {
      if (!prev) return // lần tải đầu tiên: chưa coi là "ca mới"
      const known = new Set(prev.items.map((c) => c.id))
      const arrived = next.items.filter((c) => !known.has(c.id))
      if (arrived.length === 0) return
      setFresh((f) => new Set([...f, ...arrived.map((c) => c.id)]))
      setBanner(
        arrived.length === 1
          ? `${arrived[0].severity === "emergency" ? "Ca khẩn cấp" : "Ca cảnh báo"} mới: ${shortName(arrived[0].child.name)}`
          : `${arrived.length} ca mới vừa đến`,
      )
      setTimeout(() => setFresh((f) => new Set([...f].filter((id) => !arrived.some((c) => c.id === id)))), 10_000)
    },
  })

  const now = updatedAt ?? 0
  const items = (data?.items ?? [])
    .filter((c) => (filter === "all" ? true : filter === "replied" ? c.status === "replied" : c.status !== "replied" || kept.has(c.id)))
    .sort((a, b) => (filter === "replied" ? 0 : Number(b.severity === "emergency") - Number(a.severity === "emergency")) || b.id - a.id)

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h1 className="font-heading text-2xl font-bold">Ca cần bác sĩ</h1>
        <p className="flex items-center gap-2 text-sm text-muted-foreground" aria-live="off">
          <span
            aria-hidden="true"
            className={`size-2.5 rounded-full ${error ? "bg-destructive" : "animate-pulse bg-success"}`}
          />
          {error ? "Mất kết nối, đang thử lại…" : updatedAt ? `Đang kết nối · cập nhật ${new Date(updatedAt).toLocaleTimeString("vi-VN")}` : "Đang kết nối…"}
        </p>
      </div>

      {banner && (
        <div role="status" className="flex items-center gap-2 rounded-xl bg-primary p-3 font-medium text-primary-foreground">
          <BellRing className="size-5 shrink-0" aria-hidden="true" />
          {banner}
          <button type="button" onClick={() => setBanner(null)} className="ml-auto min-h-11 px-3 text-sm underline">
            Đóng
          </button>
        </div>
      )}

      <dl className="grid grid-cols-3 gap-3">
        <Count label="Khẩn cấp đang mở" value={data?.counts.emergency_open} tone="bg-destructive text-white" />
        <Count label="Cảnh báo đang mở" value={data?.counts.warning_open} tone="bg-warning-soft text-warning" />
        <Count label="Đã trả lời" value={data?.counts.replied} tone="bg-success-soft text-success" />
      </dl>

      <div role="tablist" aria-label="Lọc ca" className="flex gap-2">
        {FILTERS.map((f) => (
          <button
            key={f.key}
            role="tab"
            aria-selected={filter === f.key}
            onClick={() => {
              setFilter(f.key)
              setKept(new Set())
            }}
            className={`min-h-11 rounded-full border px-4 font-medium focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none ${
              filter === f.key ? "border-primary bg-primary text-primary-foreground" : "bg-card hover:bg-muted"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {!data && !error && <Skeleton className="h-48 w-full" aria-busy="true" />}
      {data && items.length === 0 && (
        <div className="flex flex-col items-center gap-2 rounded-2xl border bg-card p-8 text-center text-muted-foreground">
          <Inbox className="size-8" aria-hidden="true" />
          <p className="font-medium text-foreground">Chưa có ca nào trong mục này</p>
          <p>Khi phụ huynh nhắn tin có dấu hiệu nguy hiểm hoặc cân nặng của bé có cảnh báo, ca sẽ hiện ở đây ngay.</p>
        </div>
      )}
      <div className="flex flex-col gap-4">
        {items.map((c) => (
          <CaseCard
            key={c.id}
            item={c}
            now={now}
            fresh={fresh.has(c.id)}
            onChanged={(replied) => {
              if (replied) setKept((k) => new Set(k).add(c.id))
              void reload()
            }}
          />
        ))}
      </div>
    </div>
  )
}

function Count({ label, value, tone }: { label: string; value: number | undefined; tone: string }) {
  return (
    <div className={`flex flex-col gap-0.5 rounded-xl p-3 ${tone}`}>
      <dt className="text-sm font-medium">{label}</dt>
      <dd className="font-heading text-3xl font-bold tabular-nums">{value ?? "–"}</dd>
    </div>
  )
}
