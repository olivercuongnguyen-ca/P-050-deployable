import { usePersisted } from "@/lib/use-persisted"

/** Số đo vừa lưu ở trang "Thêm chỉ số", để trang Tăng trưởng đánh dấu dòng/điểm mới và mở đúng tab. */
export type LastSaved = { childId: number; age: number; weight: number | null; metric: "weight" | "height"; at: number }

export function useLastSaved(): [LastSaved | null, (v: LastSaved) => void] {
  const [raw, set] = usePersisted("pedisafe.lastSaved", () => "")
  let parsed: LastSaved | null = null
  try {
    parsed = raw ? (JSON.parse(raw) as LastSaved) : null
  } catch {}
  return [parsed, (v) => set(JSON.stringify(v))]
}
