"use client"

import { useState } from "react"

import { useApp } from "@/components/app-provider"
import { AgeTimeline } from "@/components/age-timeline"
import { Skeleton } from "@/components/ui/skeleton"
import { VaccineGrid } from "@/components/vaccine-grid"
import { VaccineSheet } from "@/components/vaccine-sheet"
import { useVaccines } from "@/lib/hooks"
import type { VaccineStatus } from "@/lib/types"

/** Tiêm chủng theo mock M2: ma trận bệnh × mũi tràn hết chiều ngang, rồi các mốc theo tuổi. */
export default function VaccinesPage() {
  const { child, refresh } = useApp()
  const { data, error, reload } = useVaccines()
  const [selected, setSelected] = useState<VaccineStatus | null>(null)

  return (
    <div className="-mx-4 -mt-6 flex flex-col gap-4 md:mx-auto md:mt-0 md:max-w-3xl md:gap-5">
      <h1 className="sr-only">Tiêm chủng</h1>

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
          <section aria-labelledby="free-heading" className="flex flex-col gap-2">
            <div className="px-4 md:px-0">
              <h2 id="free-heading" className="font-heading text-lg font-semibold">Miễn phí — Tiêm chủng mở rộng</h2>
              <p className="text-sm text-muted-foreground">Các mũi bé cần tiêm đúng lịch tại trạm y tế xã, phường.</p>
            </div>
            <VaccineGrid items={data.filter((v) => v.program === "tcmr")} caption="Vắc xin miễn phí" onSelect={setSelected} />
          </section>
          <section aria-labelledby="paid-heading" className="flex flex-col gap-2">
            <div className="px-4 md:px-0">
              <h2 id="paid-heading" className="font-heading text-lg font-semibold">Dịch vụ — tự chọn</h2>
              <p className="text-sm text-muted-foreground">
                Có phí, không bắt buộc. Khi bé tiêm một vắc xin, các vắc xin thay thế cùng loại sẽ ghi &quot;Không cần&quot;.
              </p>
            </div>
            <VaccineGrid items={data.filter((v) => v.program !== "tcmr")} caption="Vắc xin dịch vụ" onSelect={setSelected} />
          </section>
          <div className="px-4 pt-2 md:px-0">
            <AgeTimeline items={data} ageDays={child.age_days} />
          </div>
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
