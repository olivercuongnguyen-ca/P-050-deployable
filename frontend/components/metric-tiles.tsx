import { Ruler, Scale } from "lucide-react"

import { addDays, formatDayMonth, formatKg } from "@/lib/format"
import { growthVerdict } from "@/lib/growth-text"
import type { Child, GrowthChartData } from "@/lib/types"

const CHIP = {
  success: ["bg-success-soft text-success", "Bình thường"],
  warning: ["bg-warning-soft text-warning", "Cần theo dõi"],
  danger: ["bg-destructive text-white", "Nên cho bác sĩ khám"],
  neutral: ["bg-muted text-muted-foreground", "Chưa có số đo"],
} as const

/** Hai ô chỉ số cạnh nhau: cân nặng (có kết luận) và chiều cao (đã lưu; chưa đánh giá theo WHO). Dùng ở trang chủ và trang Tăng trưởng. */
export function MetricTiles({ data, child }: { data: GrowthChartData; child: Child }) {
  const last = data.points.at(-1)
  const height = data.height_points.at(-1)
  const [chipCls, chipText] = CHIP[growthVerdict(data).tone]
  const tile = "flex flex-col gap-1.5 rounded-xl border bg-muted/50 p-3"

  return (
    <div className="grid grid-cols-2 gap-3">
      <div className={tile}>
        <p className="flex items-center gap-1.5 text-sm text-muted-foreground">
          <Scale className="size-4 text-primary" aria-hidden="true" />
          Cân nặng
        </p>
        {last ? (
          <p className="flex items-baseline gap-1.5 tabular-nums">
            <span className="font-heading text-3xl font-bold">{formatKg(last.weight_kg)}</span>
            <span className="text-muted-foreground">kg</span>
          </p>
        ) : (
          <p className="font-heading text-xl font-semibold text-muted-foreground">Chưa có</p>
        )}
        <span className={`w-fit rounded-full px-2.5 py-0.5 text-xs font-semibold ${chipCls}`}>{chipText}</span>
        {last && <p className="text-xs text-muted-foreground">Đo {formatDayMonth(addDays(child.birth_date, last.age_days))}</p>}
      </div>
      <div className={tile}>
        <p className="flex items-center gap-1.5 text-sm text-muted-foreground">
          <Ruler className="size-4 text-info" aria-hidden="true" />
          Chiều cao
        </p>
        {height ? (
          <p className="flex items-baseline gap-1.5 tabular-nums">
            <span className="font-heading text-3xl font-bold">{formatKg(height.height_cm)}</span>
            <span className="text-muted-foreground">cm</span>
          </p>
        ) : (
          <p className="font-heading text-xl font-semibold text-muted-foreground">Chưa có</p>
        )}
        <span className="w-fit rounded-full bg-muted px-2.5 py-0.5 text-xs font-semibold text-muted-foreground">
          {height ? "Đã lưu" : "Chưa có số đo"}
        </span>
        {height && <p className="text-xs text-muted-foreground">Đo {formatDayMonth(addDays(child.birth_date, height.age_days))}</p>}
      </div>
    </div>
  )
}
