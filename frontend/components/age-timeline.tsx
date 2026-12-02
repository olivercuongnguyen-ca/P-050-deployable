import { durationLabel, milestoneLabel } from "@/lib/format"
import { STATUS_UI, worstStatus } from "@/lib/status"
import type { VaccineStatus } from "@/lib/types"

const L = 9 // lề trái/phải của đường thời gian (%)

export function AgeTimeline({ items, ageDays }: { items: VaccineStatus[]; ageDays: number }) {
  // Mỗi mốc ghi tuổi tròn tháng/năm; các mũi gần nhau (vd. VNNB lần 1 và lần 2 cách 1 tuần) gộp vào cùng một mốc.
  const byLabel = new Map<string, number>()
  for (const v of [...items].sort((a, b) => a.age_days - b.age_days)) {
    const label = milestoneLabel(v.age_days)
    if (!byLabel.has(label)) byLabel.set(label, v.age_days)
  }
  const ages = [...byLabel.values()]
  if (ages.length === 0) return null
  const last = ages[ages.length - 1]
  const pastLast = ageDays > last

  // Các mốc cách đều nhau cho dễ đọc. Khi bé đã qua mốc cuối, đường kéo dài thêm một đoạn nét đứt; đoạn càng dài
  // khi bé càng lớn hơn mốc cuối (tăng theo logarit, tối đa 45% chiều dài) để thấy bé đã "đi xa" bao nhiêu.
  const tailFrac = pastLast ? Math.min(0.45, 0.12 + 0.12 * Math.log(ageDays / Math.max(last, 30))) : 0
  const end = 100 - L
  const nodeEnd = L + (end - L) * (1 - tailFrac)
  const pos = (i: number) => (ages.length === 1 ? (pastLast ? L : 50) : L + (i / (ages.length - 1)) * (nodeEnd - L))

  // Vị trí hiện tại của bé: nội suy giữa hai mốc liền kề, hoặc cuối đoạn nét đứt nếu đã qua mốc cuối.
  let here = pos(0)
  if (pastLast) here = end
  else if (ageDays >= last) here = pos(ages.length - 1)
  else if (ageDays > ages[0]) {
    const i = ages.findIndex((a) => a > ageDays) - 1
    here = pos(i) + ((ageDays - ages[i]) / (ages[i + 1] - ages[i])) * (pos(i + 1) - pos(i))
  }
  const pillLeft = Math.min(86, Math.max(14, here))

  return (
    <div className="flex flex-col gap-2">
      <h2 className="font-heading text-lg font-semibold">Các mốc tiêm theo tuổi</h2>
      <div className="relative pt-9 pb-1">
        <span
          data-testid="timeline-here"
          className="absolute top-0 -translate-x-1/2 rounded-full bg-primary px-3 py-0.5 text-xs font-semibold whitespace-nowrap text-primary-foreground"
          style={{ left: `${pillLeft}%` }}
          aria-hidden="true"
        >
          Bé ở đây
        </span>
        <span className="absolute top-6 h-3 w-0.5 -translate-x-1/2 bg-primary" style={{ left: `${here}%` }} aria-hidden="true" />
        {/* đường liền qua các mốc */}
        <div className="absolute top-[3.3rem] h-0.5 bg-border" style={{ left: `${L}%`, width: `${nodeEnd - L}%` }} aria-hidden="true" />
        {pastLast && (
          <>
            <div
              className="absolute top-[3.3rem] h-0 border-t-2 border-dashed border-primary"
              style={{ left: `${nodeEnd}%`, width: `${end - nodeEnd}%` }}
              aria-hidden="true"
            />
            <span
              className="absolute top-[3.3rem] size-3.5 -translate-x-1/2 -translate-y-[0.4rem] rounded-full border-2 border-card bg-primary"
              style={{ left: `${end}%` }}
              aria-hidden="true"
            />
          </>
        )}
        <ol aria-label="Mốc tiêm theo tuổi" className="relative m-0 flex list-none p-0">
          {ages.map((a, i) => {
            const at = items.filter((v) => milestoneLabel(v.age_days) === milestoneLabel(a))
            const status = worstStatus(at.map((v) => v.status))
            const { Icon, cls, legend } = STATUS_UI[status]
            return (
              <li key={a} className="absolute flex w-16 -translate-x-1/2 flex-col items-center gap-1 text-center" style={{ left: `${pos(i)}%` }}>
                <span className={`grid size-9 place-items-center rounded-full border-2 border-card ${cls}`}>
                  <Icon className="size-5" aria-hidden="true" />
                </span>
                {/* Màn hình hẹp (≤ 375px) có tới 10 mốc: nhãn xen kẽ hai hàng để không chồng lên nhau. */}
                <span className={`text-xs font-medium ${i % 2 === 1 ? "max-sm:mt-4" : ""}`}>{milestoneLabel(a)}</span>
                <span className="sr-only">{legend}</span>
              </li>
            )
          })}
        </ol>
        {pastLast && (
          <p
            data-testid="timeline-past"
            className="absolute top-[6.4rem] max-sm:top-[7.4rem] -translate-x-1/2 text-xs font-medium whitespace-nowrap text-primary"
            style={{ left: `${(nodeEnd + end) / 2}%` }}
          >
            Đã qua {durationLabel(ageDays - last)}
          </p>
        )}
        <div className={pastLast ? "h-[5.2rem] max-sm:h-[6.2rem]" : "h-[3.6rem] max-sm:h-[4.6rem]"} aria-hidden="true" />
      </div>
    </div>
  )
}
