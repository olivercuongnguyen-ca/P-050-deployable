"use client"

import { getChildCase } from "@/lib/api"
import { usePolling } from "@/lib/use-polling"

/** Trạng thái ca đã báo cho bác sĩ, cập nhật trực tiếp: chờ → đã xem → bác sĩ nhắn lại. Nằm trong banner đỏ. */
export function DoctorLive({ childId, caseId, doctorName }: { childId: number; caseId: number; doctorName: string }) {
  const { data } = usePolling(() => getChildCase(childId, caseId), 4000, { stopWhen: (c) => c.status === "replied" })
  const status = data?.status ?? "new"

  return (
    <div data-testid="doctor-live" data-status={status} role="status" className="flex flex-col gap-2 rounded-xl bg-white/15 p-3 text-white">
      <p className="flex items-center gap-2 font-semibold">
        {status !== "replied" && <span aria-hidden="true" className="size-2.5 shrink-0 animate-pulse rounded-full bg-white" />}
        {status === "new" && `Đã báo cho ${doctorName}. Đang chờ bác sĩ xem…`}
        {status === "seen" && `${doctorName} đã xem ca của bé và đang soạn lời nhắn…`}
        {status === "replied" && `${doctorName} đã nhắn lại:`}
      </p>
      {status === "replied" && data?.doctor_reply && (
        <p className="rounded-lg bg-white p-3 text-foreground">{data.doctor_reply}</p>
      )}
    </div>
  )
}
