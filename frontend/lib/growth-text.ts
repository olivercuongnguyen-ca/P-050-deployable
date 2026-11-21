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

export function percentileSentence(percentile: number): string {
  return `Bé nặng hơn khoảng ${Math.round(percentile)} trong 100 bé cùng tuổi và giới.`
}

/** "tăng 0,3 kg", "giảm 0,2 kg" hoặc "không đổi" (thay vì "tăng 0,0 kg"). */
export function changeText(diffKg: number): string {
  const kg = Math.abs(diffKg).toLocaleString("vi-VN", { maximumFractionDigits: 1, minimumFractionDigits: 1 })
  if (Math.abs(diffKg) < 0.05) return "cân nặng không đổi so với lần trước"
  return `${diffKg > 0 ? "tăng" : "giảm"} ${kg} kg so với lần trước`
}
