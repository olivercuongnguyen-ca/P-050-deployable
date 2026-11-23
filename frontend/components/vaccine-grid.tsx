import { formatShortDate } from "@/lib/format"
import { NEXT_UI, STATUS_UI } from "@/lib/status"
import type { VaccineStatus } from "@/lib/types"

type Row = { key: string; protects: string; cells: Map<number, VaccineStatus>; firstAge: number; nextDose: number | null }

export function buildRows(items: VaccineStatus[]): { rows: Row[]; doses: number[] } {
  const map = new Map<string, Row>()
  for (const v of items) {
    const row = map.get(v.disease_short) ?? { key: v.disease_short, protects: v.protects_against, cells: new Map(), firstAge: v.age_days, nextDose: null }
    row.cells.set(v.dose, v)
    row.firstAge = Math.min(row.firstAge, v.age_days)
    map.set(v.disease_short, row)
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

export function VaccineGrid({ items, onSelect }: { items: VaccineStatus[]; onSelect: (v: VaccineStatus) => void }) {
  const { rows, doses } = buildRows(items)
  return (
    <div className="overflow-hidden border-y bg-card md:rounded-xl md:border">
      <table className="w-full table-fixed border-collapse">
        <caption className="sr-only">Sổ tiêm chủng: mỗi hàng là một bệnh, mỗi cột là một mũi tiêm</caption>
        <thead>
          <tr className="bg-muted text-sm text-muted-foreground">
            <th scope="col" className="w-[34%] p-2 text-left font-medium">
              Phòng bệnh
            </th>
            {doses.map((d) => (
              <th key={d} scope="col" className="p-2 text-center font-medium">
                Mũi {d}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.key} className="border-t align-middle">
              <th scope="row" className="p-2 text-left font-medium">
                <span className="block">{row.key}</span>
                {row.protects && row.protects.toLowerCase() !== row.key.toLowerCase() && (
                  <span className="mt-0.5 block text-xs leading-snug font-normal text-muted-foreground">{row.protects}</span>
                )}
              </th>
              {doses.map((d) => {
                const v = row.cells.get(d)
                if (!v)
                  return (
                    <td key={d} className="p-1 text-center text-muted-foreground" aria-label="Không có mũi này">
                      <span aria-hidden="true">—</span>
                    </td>
                  )
                const isNext = row.nextDose === d
                const { Icon, cls, short } = isNext ? { ...NEXT_UI, short: STATUS_UI.upcoming.short } : STATUS_UI[v.status]
                const main = isNext ? "Sắp tới" : short(v.days_until)
                const sub = isNext ? `${v.days_until} ngày nữa` : v.status === "done" && v.given_on ? formatShortDate(v.given_on) : null
                return (
                  <td key={d} className="p-1">
                    <button
                      type="button"
                      onClick={() => onSelect(v)}
                      aria-label={`${v.disease_short}, mũi ${v.dose}: ${main}${sub ? `, ${sub}` : ""}. Chạm để xem chi tiết`}
                      className={`flex min-h-14 w-full cursor-pointer flex-col items-center justify-center gap-0.5 rounded-lg px-1 py-1.5 text-center text-xs leading-tight font-medium focus-visible:ring-3 focus-visible:ring-ring/60 focus-visible:outline-none ${cls}`}
                    >
                      <Icon className="size-4" aria-hidden="true" />
                      {main}
                      {sub && <span className="font-normal">{sub}</span>}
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

export function GridLegend() {
  return (
    <ul className="flex flex-wrap justify-center gap-x-4 gap-y-2 text-sm" aria-label="Chú giải màu và biểu tượng">
      {([...(Object.keys(STATUS_UI) as (keyof typeof STATUS_UI)[]).map((k) => ({ k, ...STATUS_UI[k] })), { k: "next", ...NEXT_UI }] as { k: string; Icon: typeof NEXT_UI.Icon; cls: string; legend: string }[]).map(({ k, Icon, cls, legend }) => {
        return (
          <li key={k} className="flex items-center gap-1.5">
            <span className={`grid size-6 place-items-center rounded-md ${cls}`}>
              <Icon className="size-4" aria-hidden="true" />
            </span>
            {legend}
          </li>
        )
      })}
    </ul>
  )
}
