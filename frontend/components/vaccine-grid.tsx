import { formatShortDate } from "@/lib/format"
import { STATUS_UI } from "@/lib/status"
import type { VaccineStatus } from "@/lib/types"

type Row = { key: string; label: string; protects: string; cells: Map<number, VaccineStatus>; firstAge: number; nextDose: number | null }

export function buildRows(items: VaccineStatus[]): { rows: Row[]; doses: number[] } {
  const map = new Map<string, Row>()
  for (const v of items) {
    // Mỗi hàng là một vắc xin (các phương án cùng bệnh, ví dụ Priorix / MMR II, là các hàng riêng).
    const age = v.age_days ?? Infinity
    const row = map.get(v.vaccine_id) ?? { key: v.vaccine_id, label: v.disease_short, protects: v.protects_against, cells: new Map(), firstAge: age, nextDose: null }
    row.cells.set(v.dose, v)
    row.firstAge = Math.min(row.firstAge, age)
    map.set(v.vaccine_id, row)
  }
  // Mũi kế tiếp của mỗi bệnh: mũi đầu tiên chưa đến lịch, khi mọi mũi trước nó đã tiêm.
  for (const row of map.values()) {
    for (const dose of [...row.cells.keys()].sort((a, b) => a - b)) {
      const v = row.cells.get(dose)!
      if (v.status === "done") continue
      if (v.status === "upcoming") row.nextDose = dose
      break
    }
  }
  const maxDose = Math.max(3, ...items.map((v) => v.dose))
  return {
    rows: [...map.values()].sort((a, b) => a.firstAge - b.firstAge),
    doses: Array.from({ length: maxDose }, (_, i) => i + 1),
  }
}

// Ô theo mock M2: nền nhạt + viền cùng tông, chữ đậm ở trên, ghi chú nhỏ bên dưới; không icon.
const CELL_CLS: Record<VaccineStatus["status"] | "next", string> = {
  done: "border border-success/30 bg-success-soft text-success",
  due_soon: "border border-warning/40 bg-warning-soft text-warning",
  overdue: "border-[1.5px] border-destructive bg-destructive/10 text-destructive",
  upcoming: "border border-dashed border-foreground/25 bg-muted text-muted-foreground",
  available: "border border-foreground/15 bg-card text-foreground",
  not_needed: "border border-transparent bg-muted/60 text-muted-foreground line-through decoration-1",
  next: "border border-info/30 bg-info-soft text-info",
}

export function VaccineGrid({ items, caption, onSelect }: { items: VaccineStatus[]; caption: string; onSelect: (v: VaccineStatus) => void }) {
  const { rows, doses } = buildRows(items)
  return (
    <div className="overflow-hidden border-y bg-card md:rounded-xl md:border">
      <table className="w-full table-fixed border-collapse">
        <caption className="sr-only">{caption}: mỗi hàng là một vắc xin, mỗi cột là một mũi tiêm</caption>
        <thead>
          <tr className="border-b bg-muted text-xs font-bold text-muted-foreground">
            <th scope="col" className="w-[32%] px-4 py-2.5 text-left font-bold">
              Phòng bệnh
            </th>
            {doses.map((d) => (
              <th key={d} scope="col" className="px-1 py-2.5 text-center font-bold">
                Mũi {d}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr
              key={row.key}
              className={`border-b align-middle last:border-b-0 ${[...row.cells.values()].every((c) => c.status === "not_needed") ? "opacity-60" : ""}`}
            >
              <th scope="row" className="py-2.5 pr-1 pl-4 text-left font-semibold">
                <span className="block text-sm leading-snug">{row.label}</span>
                {row.protects && row.protects.toLowerCase() !== row.label.toLowerCase() && (
                  <span className="mt-0.5 block text-xs leading-snug font-normal text-muted-foreground">{row.protects}</span>
                )}
              </th>
              {doses.map((d, i) => {
                const v = row.cells.get(d)
                const last = i === doses.length - 1
                const pad = `py-2.5 pl-1.5 ${last ? "pr-4" : "pr-0"}`
                if (!v)
                  return (
                    <td key={d} className={`${pad} text-center text-muted-foreground`} aria-label="Không có mũi này">
                      <span aria-hidden="true">—</span>
                    </td>
                  )
                const isNext = row.nextDose === d
                const main = isNext ? "Sắp tới" : STATUS_UI[v.status].short(v.days_until)
                const sub = isNext
                  ? `${v.days_until} ngày nữa`
                  : v.status === "done" && v.given_on
                    ? formatShortDate(v.given_on)
                    : v.status === "available" && v.days_until === null
                      ? "Khi cần"
                      : null
                return (
                  <td key={d} className={pad}>
                    <button
                      type="button"
                      onClick={() => onSelect(v)}
                      aria-label={`${v.disease_short}, mũi ${v.dose}: ${main}${sub ? `, ${sub}` : ""}. Chạm để xem chi tiết`}
                      className={`flex min-h-12 w-full cursor-pointer flex-col items-center justify-center rounded-[10px] px-1 py-1 text-center text-xs leading-tight font-bold focus-visible:ring-3 focus-visible:ring-ring/60 focus-visible:outline-none ${CELL_CLS[isNext ? "next" : v.status]}`}
                    >
                      {main}
                      {sub && <span className="mt-0.5 font-normal text-muted-foreground">{sub}</span>}
                    </button>
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
