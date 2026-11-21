import { STATUS_UI, worstStatus } from "@/lib/status"
import { milestoneLabel } from "@/lib/format"
import type { VaccineStatus } from "@/lib/types"

const L = 9 // lề trái/phải của đường thời gian (%)

export function AgeTimeline({ items, ageDays }: { items: VaccineStatus[]; ageDays: number }) {
  const ages = [...new Set(items.map((v) => v.age_days))].sort((a, b) => a - b)
  if (ages.length === 0) return null
  const pos = (i: number) => (ages.length === 1 ? 50 : L + (i / (ages.length - 1)) * (100 - 2 * L))

  // Vị trí hiện tại của bé: nội suy tuyến tính giữa hai mốc liền kề.
  let here = pos(0)
  if (ageDays >= ages[ages.length - 1]) here = pos(ages.length - 1)
  else if (ageDays > ages[0]) {
    const i = ages.findIndex((a) => a > ageDays) - 1
    here = pos(i) + ((ageDays - ages[i]) / (ages[i + 1] - ages[i])) * (pos(i + 1) - pos(i))
  }
  const markerLeft = Math.min(86, Math.max(14, here))

  return (
    <div className="flex flex-col gap-2">
      <h2 className="font-heading text-lg font-semibold">Các mốc tiêm theo tuổi</h2>
      <div className="relative pt-9 pb-1">
        <div className="absolute top-0 flex -translate-x-1/2 flex-col items-center" style={{ left: `${markerLeft}%` }} aria-hidden="true">
          <span className="rounded-full bg-primary px-3 py-0.5 text-xs font-semibold whitespace-nowrap text-primary-foreground">Bé ở đây</span>
          <span className="h-2 w-0.5 bg-primary" />
        </div>
        <div className="absolute top-[3.3rem] h-0.5 bg-border" style={{ left: `${L}%`, right: `${L}%` }} aria-hidden="true" />
        <ol aria-label="Mốc tiêm theo tuổi" className="relative m-0 flex list-none p-0">
          {ages.map((a, i) => {
            const at = items.filter((v) => v.age_days === a)
            const status = worstStatus(at.map((v) => v.status))
            const { Icon, cls, legend } = STATUS_UI[status]
            return (
              <li
                key={a}
                className="absolute flex w-16 -translate-x-1/2 flex-col items-center gap-1 text-center"
                style={{ left: `${pos(i)}%` }}
              >
                <span className={`grid size-9 place-items-center rounded-full border-2 border-card ${cls}`}>
                  <Icon className="size-5" aria-hidden="true" />
                </span>
                <span className="text-xs font-medium">{milestoneLabel(a)}</span>
                <span className="sr-only">{legend}</span>
              </li>
            )
          })}
        </ol>
        <div className="h-[3.6rem]" aria-hidden="true" />
      </div>
    </div>
  )
}
