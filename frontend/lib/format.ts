export function toLocalISO(d: Date): string {
  const m = String(d.getMonth() + 1).padStart(2, "0")
  const day = String(d.getDate()).padStart(2, "0")
  return `${d.getFullYear()}-${m}-${day}`
}

export function formatDate(iso: string): string {
  const [y, m, d] = iso.split("-")
  return `${d}/${m}/${y}`
}

export function formatDayMonth(iso: string): string {
  const [, m, d] = iso.split("-")
  return `${d}/${m}`
}

export function addDays(iso: string, days: number): string {
  const [y, m, d] = iso.split("-").map(Number)
  return toLocalISO(new Date(y, m - 1, d + days))
}

/** "1 tháng 25 ngày", "14 tháng 3 ngày", "3 tuổi 2 tháng" — theo lịch, dễ đọc với phụ huynh. */
export function formatAgeFull(birthISO: string, todayISO: string): string {
  const [by, bm, bd] = birthISO.split("-").map(Number)
  const [ty, tm, td] = todayISO.split("-").map(Number)
  if (!by || !ty) return ""
  let months = (ty - by) * 12 + (tm - bm)
  let days = td - bd
  if (days < 0) {
    months -= 1
    days += new Date(ty, tm - 1, 0).getDate() // số ngày của tháng trước
  }
  if (months < 0) return "chưa sinh"
  const years = Math.floor(months / 12)
  const rest = months % 12
  if (years >= 3) return rest ? `${years} tuổi ${rest} tháng` : `${years} tuổi`
  if (months >= 12) return `${months} tháng` // từ 1 đến dưới 3 tuổi nói theo tháng, không nói thêm ngày ("35 tháng", không phải "35 tháng 30 ngày")
  if (months >= 1) return days ? `${months} tháng ${days} ngày` : `${months} tháng`
  return `${days} ngày`
}

/** Bỏ phần "(sơ sinh)" cũ trong tên để hiển thị gọn: "Bé An (sơ sinh)" -> "Bé An". */
export function shortName(name: string): string {
  return name.replace(/\s*\(.*?\)\s*/g, " ").trim()
}

export function sexLabel(sex: "boys" | "girls"): string {
  return sex === "boys" ? "nam" : "nữ"
}

/** Nhãn mốc tuổi trên dòng thời gian: 0 -> "Sơ sinh", 60 -> "2 tháng", 270 -> "9 tháng". */
export function milestoneLabel(days: number): string {
  if (days <= 0) return "Sơ sinh"
  if (days < 30) return `${days} ngày`
  const months = Math.round(days / 30.4375)
  if (months < 24) return `${months} tháng`
  return `${Math.floor(months / 12)} tuổi`
}

export function formatKg(kg: number): string {
  return kg.toLocaleString("vi-VN", { maximumFractionDigits: 1, minimumFractionDigits: 1 })
}

/** Khoảng thời gian dài bao lâu, nói như người: "26 tháng", "2 năm 3 tháng". */
export function durationLabel(days: number): string {
  const months = Math.max(1, Math.round(days / 30.4375))
  if (months < 24) return `${months} tháng`
  const years = Math.floor(months / 12)
  const rest = months % 12
  return rest ? `${years} năm ${rest} tháng` : `${years} năm`
}

/** "vừa xong", "5 phút trước", "2 giờ trước", "3 ngày trước". `nowMs` truyền vào để dễ kiểm thử. */
export function timeAgo(iso: string, nowMs: number): string {
  const sec = Math.max(0, Math.round((nowMs - new Date(iso).getTime()) / 1000))
  if (sec < 60) return "vừa xong"
  if (sec < 3600) return `${Math.floor(sec / 60)} phút trước`
  if (sec < 86400) return `${Math.floor(sec / 3600)} giờ trước`
  return `${Math.floor(sec / 86400)} ngày trước`
}

export function clockTime(iso: string): string {
  return new Date(iso).toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" })
}

/** "21/11/26" — ngắn gọn cho ô hẹp. */
export function formatShortDate(iso: string): string {
  const [y, m, d] = iso.split("-")
  return `${d}/${m}/${y.slice(2)}`
}
