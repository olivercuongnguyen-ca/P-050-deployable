import { CalendarClock, CircleCheck, CircleDashed, CircleMinus, Clock, TriangleAlert } from "lucide-react"

import type { VaccineStatusName } from "@/lib/types"

// Luôn có icon + chữ: không truyền đạt chỉ bằng màu.
export function StatusBadge({ status, daysUntil }: { status: VaccineStatusName; daysUntil: number | null }) {
  const base = "inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-medium whitespace-nowrap"
  if (status === "done")
    return (
      <span className={`${base} bg-success-soft text-success`}>
        <CircleCheck className="size-4" aria-hidden="true" />
        Đã tiêm
      </span>
    )
  if (status === "overdue")
    return (
      <span className={`${base} bg-destructive text-white`}>
        <TriangleAlert className="size-4" aria-hidden="true" />
        Quá hạn {Math.abs(daysUntil ?? 0)} ngày
      </span>
    )
  if (status === "due_soon")
    return (
      <span className={`${base} bg-warning-soft text-warning`}>
        <Clock className="size-4" aria-hidden="true" />
        {daysUntil === 0 ? "Đến hạn hôm nay" : `Còn ${daysUntil} ngày`}
      </span>
    )
  if (status === "available")
    return (
      <span className={`${base} bg-muted text-foreground`}>
        <CircleDashed className="size-4" aria-hidden="true" />
        {daysUntil === null ? "Tiêm khi cần" : "Có thể tiêm (tự chọn)"}
      </span>
    )
  if (status === "not_needed")
    return (
      <span className={`${base} bg-muted text-muted-foreground`}>
        <CircleMinus className="size-4" aria-hidden="true" />
        Không cần (đã chọn vắc xin khác)
      </span>
    )
  return (
    <span className={`${base} bg-muted text-muted-foreground`}>
      <CalendarClock className="size-4" aria-hidden="true" />
      Còn {daysUntil} ngày
    </span>
  )
}
