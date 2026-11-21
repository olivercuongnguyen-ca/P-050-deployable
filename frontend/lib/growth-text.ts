import { addDays, durationLabel, formatDayMonth } from "@/lib/format"
import type { GrowthChartData } from "@/lib/types"

export type Verdict = { tone: "success" | "warning" | "danger" | "neutral"; headline: string; lines: string[] }

/** Diễn giải kết quả tăng trưởng bằng lời thường (Z, bách phân vị chỉ nằm trong bảng chi tiết). */
export function growthVerdict(data: GrowthChartData): Verdict {
  const last = data.points.at(-1)
  if (!last) {
    return { tone: "neutral", headline: "Chưa có số đo cân nặng", lines: ["Hãy thêm cân nặng của bé để theo dõi tăng trưởng."] }
  }
  const codes = data.flags.map((f) => f.code)
  const lines: string[] = []
  if (codes.includes("underweight")) lines.push("Cân nặng thấp hơn nhiều so với đa số bé cùng tuổi và giới.")
  if (codes.includes("overweight")) lines.push("Cân nặng cao hơn nhiều so với đa số bé cùng tuổi và giới.")
  if (codes.includes("faltering")) lines.push("Bé tăng cân chậm hơn so với lần đo trước.")
  if (codes.length === 0) {
    return {
      tone: "success",
      headline: "Bé đang phát triển bình thường",
      lines: ["Cân nặng nằm trong mức thường gặp so với chuẩn của WHO."],
    }
  }
  lines.push("Đây là cảnh báo sàng lọc, không phải chẩn đoán. Hãy trao đổi với bác sĩ nhi.")
  return {
    tone: codes.includes("faltering") && codes.length === 1 ? "warning" : "danger",
    headline: codes.includes("faltering") && codes.length === 1 ? "Cần theo dõi thêm" : "Nên cho bác sĩ nhi kiểm tra",
    lines,
  }
}

const MS_PER_DAY = 86_400_000
const daysBetween = (fromISO: string, toISO: string) => {
  const [fy, fm, fd] = fromISO.split("-").map(Number)
  const [ty, tm, td] = toISO.split("-").map(Number)
  return Math.round((Date.UTC(ty, tm - 1, td) - Date.UTC(fy, fm - 1, fd)) / MS_PER_DAY)
}

/** "hôm nay", "hôm qua", "12 ngày trước", "3 tháng trước", "2 năm 3 tháng trước". */
export function agoLabel(days: number): string {
  if (days <= 0) return "hôm nay"
  if (days === 1) return "hôm qua"
  if (days < 30) return `${days} ngày trước`
  return `${durationLabel(days)} trước`
}

/** "Đo ngày 21/11 (hôm nay) · tăng 2,6 kg so với lần đo ngày 21/08 (3 tháng trước)". */
export function measurementLine(
  birthISO: string,
  todayISO: string,
  last: { age_days: number; weight_kg: number },
  prev?: { age_days: number; weight_kg: number },
): string {
  const lastDate = addDays(birthISO, last.age_days)
  const head = `Đo ngày ${formatDayMonth(lastDate)} (${agoLabel(daysBetween(lastDate, todayISO))})`
  if (!prev) return head
  const prevDate = addDays(birthISO, prev.age_days)
  const diff = last.weight_kg - prev.weight_kg
  const kg = Math.abs(diff).toLocaleString("vi-VN", { maximumFractionDigits: 1, minimumFractionDigits: 1 })
  const change = Math.abs(diff) < 0.05 ? "cân nặng không đổi" : `${diff > 0 ? "tăng" : "giảm"} ${kg} kg`
  return `${head} · ${change} so với lần đo ngày ${formatDayMonth(prevDate)} (${agoLabel(daysBetween(prevDate, todayISO))})`
}
