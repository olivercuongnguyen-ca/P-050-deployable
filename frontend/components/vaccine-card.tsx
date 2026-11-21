"use client"

import { Syringe } from "lucide-react"
import { useCallback, useEffect, useRef, useState } from "react"

import { useApp } from "@/components/app-provider"
import { StatusBadge } from "@/components/status-badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { getVaccines, markVaccinated } from "@/lib/api"
import { formatDate } from "@/lib/format"
import type { VaccineStatus } from "@/lib/types"

export function VaccineCard() {
  const { child, today, version, refresh, ready } = useApp()
  const [items, setItems] = useState<VaccineStatus[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState<string | null>(null)
  const childId = child?.id
  const seq = useRef(0) // chỉ nhận kết quả của lần gọi mới nhất (tránh phản hồi cũ ghi đè)

  const load = useCallback(() => {
    if (!childId || !today) return Promise.resolve()
    const mine = ++seq.current
    return getVaccines(childId, today)
      .then((v) => {
        if (mine !== seq.current) return
        setItems(v)
        setError(null)
      })
      .catch((e: Error) => {
        if (mine === seq.current) setError(e.message)
      })
  }, [childId, today])

  useEffect(() => {
    load()
  }, [load, version])

  async function onMark(v: VaccineStatus) {
    if (!childId) return
    const key = `${v.vaccine}-${v.dose}`
    setBusy(key)
    try {
      await markVaccinated(childId, v.vaccine, v.dose, today)
      await load()
      refresh() // cập nhật số trên chuông
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(null)
    }
  }

  // Mũi cần chú ý lên trước, mũi đã tiêm xuống cuối.
  const sorted = [...(items ?? [])].sort(
    (a, b) => Number(a.status === "done") - Number(b.status === "done") || a.due_date.localeCompare(b.due_date),
  )

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <Syringe className="size-5 text-primary" aria-hidden="true" />
          Tiêm chủng
        </CardTitle>
        <CardDescription>
          {child ? `Lịch tiêm của ${child.name}, tính đến ngày ${formatDate(today)}.` : "Đang tải…"}
        </CardDescription>
      </CardHeader>
      <CardContent>
        {error && (
          <p role="alert" className="mb-3 rounded-lg bg-destructive/10 p-3 text-destructive">
            {error}
          </p>
        )}
        {!ready || items === null ? (
          <div className="flex flex-col gap-3" aria-busy="true">
            <Skeleton className="h-20 w-full" />
            <Skeleton className="h-20 w-full" />
          </div>
        ) : sorted.length === 0 ? (
          <p className="text-muted-foreground">Chưa có lịch tiêm cho bé này.</p>
        ) : (
          <ul className="flex flex-col gap-3">
            {sorted.map((v) => {
              const key = `${v.vaccine}-${v.dose}`
              return (
                <li
                  key={key}
                  className={`flex flex-col gap-3 rounded-xl border p-4 sm:flex-row sm:items-center sm:justify-between ${
                    v.status === "done" ? "bg-muted/50" : "bg-card"
                  }`}
                >
                  <div className="flex flex-col gap-1.5">
                    <span className="font-medium">
                      {v.vaccine} <span className="text-muted-foreground">· mũi {v.dose}</span>
                    </span>
                    <span className="text-muted-foreground tabular-nums">Dự kiến: {formatDate(v.due_date)}</span>
                    <span>
                      <StatusBadge status={v.status} daysUntil={v.days_until} />
                    </span>
                  </div>
                  {v.status !== "done" && (
                    <Button
                      variant={v.status === "upcoming" ? "outline" : "default"}
                      disabled={busy === key}
                      onClick={() => onMark(v)}
                      aria-label={`Đánh dấu đã tiêm: ${v.vaccine}, mũi ${v.dose}`}
                    >
                      {busy === key ? "Đang lưu…" : "Đánh dấu đã tiêm"}
                    </Button>
                  )}
                </li>
              )
            })}
          </ul>
        )}
      </CardContent>
    </Card>
  )
}
