"use client"

import { Clock, TriangleAlert } from "lucide-react"
import Link from "next/link"
import { useState } from "react"

import { useApp } from "@/components/app-provider"
import { AgeTimeline } from "@/components/age-timeline"
import { ChildLine } from "@/components/child-line"
import { Skeleton } from "@/components/ui/skeleton"
import { GridLegend, VaccineGrid } from "@/components/vaccine-grid"
import { VaccineReferenceSection } from "@/components/vaccine-reference"
import { VaccineSheet } from "@/components/vaccine-sheet"
import { shortName } from "@/lib/format"
import { useVaccines } from "@/lib/hooks"
import { nextActions } from "@/lib/next-action"
import type { VaccineStatus } from "@/lib/types"

/** Sổ tiêm chủng theo mock M2: khối hồ sơ + ô "cần chú ý", ma trận bệnh × mũi tràn hết chiều ngang, chú giải, rồi các mốc theo tuổi. */
export default function VaccinesPage() {
  const { child, refresh } = useApp()
  const { data, error, reload } = useVaccines()
  const [selected, setSelected] = useState<VaccineStatus | null>(null)
  const alerts = data && child ? nextActions(data, shortName(child.name)).filter((a) => a.tone === "danger" || a.tone === "warning") : []

  return (
    <div className="-mx-4 -mt-6 flex flex-col gap-4 md:mx-auto md:mt-0 md:max-w-3xl md:gap-5">
      <section aria-label="Hồ sơ" className="flex flex-col gap-2 border-b bg-card px-4 py-3 md:rounded-2xl md:border">
        <div className="flex items-center justify-between gap-2">
          <h1 className="font-heading text-lg font-bold">Sổ tiêm chủng</h1>
          <Link href="/profile" className="flex min-h-11 items-center text-sm font-bold text-primary">
            Hồ sơ ›
          </Link>
        </div>
        <p className="text-muted-foreground">
          <ChildLine />
        </p>
        {alerts.length > 0 && (
          <div className="flex flex-col gap-1.5 rounded-xl border-2 border-warning/40 bg-warning-soft p-3">
            <p className="text-xs font-bold tracking-wide text-warning uppercase">Cần chú ý</p>
            {alerts.map((a) => (
              <p key={a.title} className="flex gap-2 text-base">
                {a.tone === "danger" ? (
                  <TriangleAlert className="mt-0.5 size-5 shrink-0 text-destructive" aria-hidden="true" />
                ) : (
                  <Clock className="mt-0.5 size-5 shrink-0 text-warning" aria-hidden="true" />
                )}
                <span>
                  <b>{a.title}.</b> {a.text}
                </span>
              </p>
            ))}
          </div>
        )}
        <p className="text-sm text-muted-foreground">Chạm vào một ô để xem chi tiết và ghi lại mũi bé đã tiêm.</p>
      </section>

      {error && (
        <p role="alert" className="mx-4 rounded-lg bg-destructive/10 p-3 text-destructive md:mx-0">
          {error}
        </p>
      )}
      {!data && !error && (
        <div className="flex flex-col gap-3 px-4 md:px-0" aria-busy="true">
          <Skeleton className="h-64 w-full" />
        </div>
      )}
      {data && child && (
        <>
          <VaccineGrid items={data} onSelect={setSelected} />
          <div className="px-4 md:px-0">
            <GridLegend />
          </div>
          <div className="px-4 pt-2 md:px-0">
            <AgeTimeline items={data} ageDays={child.age_days} />
          </div>
          <VaccineReferenceSection />
        </>
      )}
      <VaccineSheet
        item={selected}
        onClose={() => setSelected(null)}
        onChanged={() => {
          reload()
          refresh() // cập nhật số trên chuông
        }}
      />
    </div>
  )
}
