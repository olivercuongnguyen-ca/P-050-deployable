"use client"

import { useEffect, useState } from "react"

import { getVaccineReference } from "@/lib/api"
import type { VaccineReference } from "@/lib/types"

/**
 * Hai nhóm KHÔNG có ngày đến hạn nên không nằm trong lưới sổ tiêm:
 * - bệnh bắt buộc trong TCMR nhưng chưa có lịch cụ thể (HPV);
 * - vắc xin tự nguyện (dịch vụ, có phí) chỉ để tham khảo.
 * Không bao giờ hiện "quá hạn" và không vào thông báo.
 */
export function VaccineReferenceSection() {
  const [ref, setRef] = useState<VaccineReference | null>(null)
  useEffect(() => {
    getVaccineReference().then(setRef).catch(() => setRef(null))
  }, [])
  if (!ref) return null
  return (
    <div className="flex flex-col gap-6">
      {ref.required_pending_schedule.length > 0 && (
        <section aria-labelledby="pending-title" className="flex flex-col gap-2">
          <h2 id="pending-title" className="font-heading text-lg font-semibold">
            Bắt buộc — chưa có lịch cụ thể
          </h2>
          <ul className="flex flex-col gap-2">
            {ref.required_pending_schedule.map((v) => (
              <li key={v.vaccine} className="rounded-xl border bg-card p-3">
                <p className="font-medium">
                  {v.vaccine} <span className="font-normal text-muted-foreground">— {v.disease}</span>
                </p>
                <p className="mt-1 text-sm text-muted-foreground">Chưa có lịch cụ thể. {v.note}</p>
              </li>
            ))}
          </ul>
        </section>
      )}
      {ref.optional.length > 0 && (
        <section aria-labelledby="optional-title" className="flex flex-col gap-2">
          <h2 id="optional-title" className="font-heading text-lg font-semibold">
            Tự nguyện (dịch vụ, có phí)
          </h2>
          <p className="text-sm text-muted-foreground">
            Chỉ để tham khảo, không có ngày đến hạn và không tính là quá hạn. Hỏi bác sĩ hoặc cơ sở tiêm chủng để chọn lịch phù hợp với bé.
          </p>
          <ul className="flex flex-col gap-2">
            {ref.optional.map((v) => (
              <li key={v.name} className="rounded-xl border bg-card p-3">
                <p className="font-medium">{v.name}</p>
                <p className="text-sm text-muted-foreground">Phòng: {v.protects_against}</p>
                <p className="mt-1 text-sm text-muted-foreground">{v.note}</p>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  )
}
