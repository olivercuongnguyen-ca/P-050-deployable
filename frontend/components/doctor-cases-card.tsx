"use client"

import { Check, Clock, Eye, Stethoscope } from "lucide-react"

import { useApp } from "@/components/app-provider"
import { clockTime, shortName, timeAgo } from "@/lib/format"
import { getChildCases } from "@/lib/api"
import type { ChildCase } from "@/lib/types"
import { usePolling } from "@/lib/use-polling"

const LABEL = {
  new: { text: "Đang chờ bác sĩ xem", Icon: Clock, cls: "bg-muted text-foreground" },
  seen: { text: "Bác sĩ đã xem", Icon: Eye, cls: "bg-secondary text-primary" },
  replied: { text: "Bác sĩ đã nhắn lại", Icon: Check, cls: "bg-success-soft text-success" },
} as const

/** Trên trang chủ: các ca đã tự động báo cho bác sĩ và lời nhắn của bác sĩ (cập nhật trực tiếp). */
export function DoctorCasesCard() {
  const { child } = useApp()
  if (!child) return null
  return <Inner key={child.id} childId={child.id} name={shortName(child.name)} />
}

function Inner({ childId, name }: { childId: number; name: string }) {
  const { data, updatedAt } = usePolling(() => getChildCases(childId), 5000)
  if (!data || data.items.length === 0) return null
  const now = updatedAt ?? 0
  const items: ChildCase[] = data.items.slice(0, 3)

  return (
    <section aria-labelledby="doctor-title" className="flex flex-col gap-3">
      <h2 id="doctor-title" className="flex items-center gap-2 font-heading text-xl font-semibold">
        <Stethoscope className="size-5 text-primary" aria-hidden="true" />
        Liên hệ bác sĩ
      </h2>
      <p className="text-muted-foreground">
        Khi {name} có dấu hiệu nguy hiểm hoặc cảnh báo tăng trưởng, PediSafe tự báo cho {data.doctor.name}.
      </p>
      {items.map((c) => {
        const { text, Icon, cls } = LABEL[c.status]
        return (
          <div key={c.id} data-testid="parent-case" data-status={c.status} className="flex flex-col gap-2 rounded-xl border bg-card p-4">
            <div className="flex flex-wrap items-center gap-2">
              <span className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-medium ${cls}`}>
                <Icon className="size-4" aria-hidden="true" />
                {text}
              </span>
              <span className="text-sm text-muted-foreground">{timeAgo(c.created_at, now)}</span>
            </div>
            <p className="font-medium">{c.title}</p>
            {c.summary && <p className="text-muted-foreground">{c.summary}</p>}
            {c.status === "replied" && c.doctor_reply && (
              <div className="rounded-lg bg-success-soft p-3 text-success">
                <p className="text-sm font-semibold">
                  {data.doctor.name} nhắn{c.replied_at ? ` lúc ${clockTime(c.replied_at)}` : ""}:
                </p>
                <p>{c.doctor_reply}</p>
              </div>
            )}
          </div>
        )
      })}
    </section>
  )
}
