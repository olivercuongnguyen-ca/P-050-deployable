import { Calendar, CalendarClock, CircleCheck, Clock, TriangleAlert } from "lucide-react"

import type { VaccineStatusName } from "@/lib/types"

// Một nơi định nghĩa giao diện của từng trạng thái: luôn có icon + chữ, không chỉ màu.
export const STATUS_UI: Record<
  VaccineStatusName,
  { Icon: typeof Clock; cls: string; short: (daysUntil: number) => string; legend: string }
> = {
  done: { Icon: CircleCheck, cls: "bg-success-soft text-success", short: () => "Đã tiêm", legend: "Đã tiêm" },
  due_soon: {
    Icon: Clock,
    cls: "bg-warning-soft text-warning",
    short: (d) => (d === 0 ? "Hôm nay" : `Còn ${d} ngày`),
    legend: "Sắp đến hạn (trong 7 ngày)",
  },
  overdue: { Icon: TriangleAlert, cls: "bg-warning-strong text-warning-strong-foreground", short: () => "Quá hạn", legend: "Quá hạn" },
  upcoming: { Icon: Calendar, cls: "border border-dashed bg-muted text-muted-foreground", short: (d) => `Còn ${d} ngày`, legend: "Chưa đến lịch" },
}

/** Mũi kế tiếp của một bệnh (mũi chưa đến lịch, các mũi trước đã tiêm): nổi bật màu xanh để biết "tiếp theo là mũi nào". */
export const NEXT_UI = { Icon: CalendarClock, cls: "bg-info-soft text-info", legend: "Mũi kế tiếp" }

/** Trạng thái "tệ nhất" của một nhóm mũi (dùng cho chấm trên dòng thời gian). */
export function worstStatus(statuses: VaccineStatusName[]): VaccineStatusName {
  if (statuses.every((s) => s === "done")) return "done"
  for (const s of ["overdue", "due_soon", "upcoming"] as const) if (statuses.includes(s)) return s
  return "done"
}
