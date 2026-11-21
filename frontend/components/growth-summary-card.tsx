"use client"

import Link from "next/link"

import { useApp } from "@/components/app-provider"
import { VerdictBanner } from "@/components/verdict-banner"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import { addDays, formatDayMonth, formatKg } from "@/lib/format"
import { changeText, growthVerdict, percentileSentence } from "@/lib/growth-text"
import { useGrowth } from "@/lib/hooks"

export function GrowthSummaryCard() {
  const { child } = useApp()
  const { data, error } = useGrowth()
  const last = data?.points.at(-1)
  const prev = data && data.points.length > 1 ? data.points.at(-2) : undefined
  const diff = last && prev ? last.weight_kg - prev.weight_kg : null

  return (
    <section aria-labelledby="growth-title" className="flex flex-col gap-3">
      <h2 id="growth-title" className="font-heading text-xl font-semibold">
        Cân nặng
      </h2>
      {error && (
        <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
          {error}
        </p>
      )}
      {!data && !error && <Skeleton className="h-40 w-full" aria-busy="true" />}
      {data && child && (
        <div className="flex flex-col gap-3 rounded-xl border bg-card p-4">
          {last ? (
            <>
              <p className="flex items-baseline gap-2 tabular-nums">
                <span className="font-heading text-4xl font-bold">{formatKg(last.weight_kg)}</span>
                <span className="text-lg text-muted-foreground">kg</span>
              </p>
              <p className="text-muted-foreground">
                Đo ngày {formatDayMonth(addDays(child.birth_date, last.age_days))}
                {diff !== null && (
                  <>
                    {" "}
                    · {changeText(diff)}
                  </>
                )}
              </p>
              <p>{percentileSentence(last.percentile)}</p>
            </>
          ) : null}
          <VerdictBanner verdict={growthVerdict(data)} />
          <div className="flex flex-wrap gap-2">
            <Button asChild>
              <Link href="/growth#them-so-do">Cập nhật cân nặng</Link>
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
