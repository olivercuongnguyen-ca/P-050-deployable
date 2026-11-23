"use client"

import { useState } from "react"

import { useApp } from "@/components/app-provider"
import { AgeTimeline } from "@/components/age-timeline"
import { Skeleton } from "@/components/ui/skeleton"
import { VaccineGrid } from "@/components/vaccine-grid"
import { VaccineReferenceSection } from "@/components/vaccine-reference"
import { VaccineSheet } from "@/components/vaccine-sheet"
import { useVaccines } from "@/lib/hooks"
import type { VaccineStatus } from "@/lib/types"

/** Sổ tiêm chủng theo mock M2: ma trận bệnh × mũi tràn hết chiều ngang, rồi các mốc theo tuổi. */
export default function VaccinesPage() {
  const { child, refresh } = useApp()
  const { data, error, reload } = useVaccines()
  const [selected, setSelected] = useState<VaccineStatus | null>(null)

  return (
    <div className="-mx-4 -mt-6 flex flex-col gap-4 md:mx-auto md:mt-0 md:max-w-3xl md:gap-5">
      <h1 className="sr-only">Sổ tiêm chủng</h1>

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
