"use client"

import Link from "next/link"

import { useApp } from "@/components/app-provider"
import { MetricTiles } from "@/components/metric-tiles"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import { growthVerdict, measurementLine } from "@/lib/growth-text"
import { useGrowth } from "@/lib/hooks"
import { VerdictBanner } from "@/components/verdict-banner"

/** Hai ô chỉ số (cân nặng, chiều cao) + kết luận bằng lời thường cho cân nặng. */
export function GrowthSummaryCard() {
  const { child, today } = useApp()
  const { data, error } = useGrowth()
  const last = data?.points.at(-1)
  const prev = data && data.points.length > 1 ? data.points.at(-2) : undefined
  const verdict = data ? growthVerdict(data) : null

  return (
    <section aria-labelledby="growth-title" className="flex flex-col gap-3">
      <h2 id="growth-title" className="font-heading text-xl font-semibold">
        Chỉ số của bé
      </h2>
      {error && (
        <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
          {error}
        </p>
      )}
      {!data && !error && <Skeleton className="h-40 w-full" aria-busy="true" />}
      {data && child && verdict && (
        <div className="flex flex-col gap-3 rounded-xl border bg-card p-4">
          <MetricTiles data={data} child={child} />
          {last && <p className="text-muted-foreground">{measurementLine(child.birth_date, today, last, prev)}</p>}
          <VerdictBanner verdict={verdict} />
          <div className="flex flex-wrap gap-2">
            <Button asChild>
              <Link href="/growth#them-so-do">Cập nhật chỉ số</Link>
            </Button>
            <Button asChild variant="outline">
              <Link href="/growth">Xem biểu đồ</Link>
            </Button>
          </div>
        </div>
      )}
    </section>
  )
}
