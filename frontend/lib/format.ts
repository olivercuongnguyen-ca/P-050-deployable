export function toLocalISO(d: Date): string {
  const m = String(d.getMonth() + 1).padStart(2, "0")
  const day = String(d.getDate()).padStart(2, "0")
  return `${d.getFullYear()}-${m}-${day}`
}

export function formatDate(iso: string): string {
  const [y, m, d] = iso.split("-")
  return `${d}/${m}/${y}`
}

export function formatAge(ageMonths: number): string {
  if (ageMonths < 1) return "dưới 1 tháng"
  if (ageMonths < 24) return `${Math.round(ageMonths)} tháng`
  const years = Math.floor(ageMonths / 12)
  const rest = Math.round(ageMonths - years * 12)
  return rest ? `${years} tuổi ${rest} tháng` : `${years} tuổi`
}
