import { formatDate, formatDayMonth } from "@/lib/format"
import type { VaccineStatus } from "@/lib/types"

export type Action = { tone: "danger" | "warning" | "info" | "success"; title: string; text: string }

const label = (v: VaccineStatus) => `${v.disease_short} (mũi ${v.dose})`
const list = (items: VaccineStatus[]) => items.map(label).join(", ")

/** Biến trạng thái từng mũi thành 1–2 câu "việc cần làm" dễ hiểu cho phụ huynh. */
export function nextActions(items: VaccineStatus[], childName: string): Action[] {
  const out: Action[] = []
  const overdue = items.filter((v) => v.status === "overdue").sort((a, b) => a.days_until! - b.days_until!)
  if (overdue.length) {
    out.push({
      tone: "danger",
      title: `${childName} đã quá hạn ${overdue.length} mũi tiêm`,
      text: `${list(overdue)}. Hãy hỏi cơ sở tiêm chủng hoặc bác sĩ để được hướng dẫn.`,
    })
  }
  const soon = items.filter((v) => v.status === "due_soon")
  if (soon.length) {
    const nearest = Math.min(...soon.map((v) => v.days_until!))
    const group = soon.filter((v) => v.days_until === nearest)
    const when = nearest === 0 ? "Hôm nay" : `Còn ${nearest} ngày nữa (${formatDayMonth(group[0].due_date!)})`
    out.push({ tone: "warning", title: "Sắp đến lịch tiêm", text: `${when} đến lịch tiêm: ${list(group)}.` })
  }
  if (out.length === 0) {
    const next = items.filter((v) => v.status === "upcoming" && !v.optional).sort((a, b) => a.days_until! - b.days_until!)[0]
    out.push(
      next
        ? {
            tone: "info",
            title: "Chưa có mũi nào cần tiêm ngay",
            text: `Mũi tiếp theo: ${label(next)} vào ngày ${formatDate(next.due_date!)} (còn ${next.days_until} ngày).`,
          }
        : { tone: "success", title: "Không còn mũi miễn phí nào cần tiêm", text: `${childName} đã tiêm hết các mũi trong lịch tiêm chủng mở rộng. Các vắc xin dịch vụ là tự chọn, hãy hỏi bác sĩ để chọn mũi phù hợp.` },
    )
  }
  return out
}
