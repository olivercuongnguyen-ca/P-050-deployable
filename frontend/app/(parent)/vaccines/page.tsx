"use client"

import { useState } from "react"

import { useApp } from "@/components/app-provider"
import { AgeTimeline } from "@/components/age-timeline"
import { ChildLine } from "@/components/child-line"
import { GridLegend, VaccineGrid } from "@/components/vaccine-grid"
import { VaccineReferenceSection } from "@/components/vaccine-reference"
import { VaccineSheet } from "@/components/vaccine-sheet"
import { Skeleton } from "@/components/ui/skeleton"
import { useVaccines } from "@/lib/hooks"
import type { VaccineStatus } from "@/lib/types"

export default function VaccinesPage() {
  const { child, refresh } = useApp()
  const { data, error, reload } = useVaccines()
  const [selected, setSelected] = useState<VaccineStatus | null>(null)

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6">
      <div>
        <h1 className="font-heading text-2xl font-bold">Sổ tiêm chủng</h1>
        <p className="text-muted-foreground"><ChildLine /></p>
        <p className="text-muted-foreground">Chạm vào một ô để xem chi tiết và ghi lại mũi bé đã tiêm.</p>
      </div>
      {error && (
        <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
          {error}
        </p>
      )}
      {!data && !error && (
        <div className="flex flex-col gap-3" aria-busy="true">
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-64 w-full" />
        </div>
      )}
      {data && child && (
        <>
          <AgeTimeline items={data} ageDays={child.age_days} />
          <VaccineGrid items={data} onSelect={setSelected} />
          <GridLegend />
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
