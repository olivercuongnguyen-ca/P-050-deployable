"use client"

import { ChevronLeft, ShieldCheck } from "lucide-react"
import Link from "next/link"
import { useMemo, useState } from "react"
import { Area, CartesianGrid, ComposedChart, Line, ResponsiveContainer, XAxis, YAxis } from "recharts"

import { useApp } from "@/components/app-provider"
import { MetricTiles } from "@/components/metric-tiles"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import { VerdictBanner } from "@/components/verdict-banner"
import { addDays, formatAgeFull, formatDate, formatKg, shortName } from "@/lib/format"
import { growthVerdict, measurementLine } from "@/lib/growth-text"
import { useGrowth, useVaccines } from "@/lib/hooks"
import { useLastSaved } from "@/lib/last-saved"
import { useNowMinute } from "@/lib/use-persisted"

const DAYS_PER_MONTH = 30.4375
const MONTH = (days: number) => days / DAYS_PER_MONTH
type Metric = "weight" | "height"

function niceAxis(values: number[], pad: number, step: number) {
  const lo = Math.floor((Math.min(...values) - pad) / step) * step
  const hi = Math.ceil((Math.max(...values) + pad) / step) * step
  return { lo, hi, ticks: Array.from({ length: Math.floor((hi - lo) / step) + 1 }, (_, i) => lo + i * step) }
}

export function GrowthPanel() {
  const { child, today } = useApp()
  const { data, error } = useGrowth()
  const vaccines = useVaccines()
  const [lastSaved] = useLastSaved()
  const nowMin = useNowMinute()
  const [pickedMetric, setMetric] = useState<Metric | null>(null)
  const [tableOpenPicked, setTableOpen] = useState<boolean | null>(null)
  // Số đo vừa lưu ở trang "Thêm chỉ số" (trong 10 phút gần nhất): đánh dấu dòng/điểm mới, mở bảng và đúng tab.
  const fresh = lastSaved && child && lastSaved.childId === child.id && nowMin * 60_000 - lastSaved.at < 10 * 60_000 ? lastSaved : null
  const highlight = fresh && fresh.weight !== null ? { age: fresh.age, weight: fresh.weight } : null
  const metric: Metric = pickedMetric ?? fresh?.metric ?? "weight"
  const tableOpen = tableOpenPicked ?? Boolean(fresh)
  const overdue = vaccines.data?.filter((v) => v.status === "overdue").length ?? 0

  const view = useMemo(() => {
    if (!data) return null
    const ageNow = MONTH(data.child.age_days)
    const xMax = Math.min(60, Math.max(12, Math.ceil((ageNow + 6) / 6) * 6))
    const step = xMax <= 12 ? 1 : xMax <= 36 ? 3 : 6
    const ticks = Array.from({ length: Math.floor(xMax / step) + 1 }, (_, i) => i * step)
    // Cân nặng: hai vùng màu thay cho 5 đường: P3–P97 (94 trong 100 bé) và P15–P85 (70 trong 100 bé), cộng đường giữa.
    const rows = data.ages_days
      .map((d, i) => ({
        x: MONTH(d),
        wide: [data.curves["3"][i], data.curves["97"][i]] as [number, number],
        mid: [data.curves["15"][i], data.curves["85"][i]] as [number, number],
        median: data.curves["50"][i],
      }))
      .filter((r) => r.x <= xMax)
    const points = data.points.map((p) => ({ x: MONTH(p.age_days), weight_kg: p.weight_kg }))
    const heights = data.height_points.map((p) => ({ x: MONTH(p.age_days), height_cm: p.height_cm }))
    const wy = niceAxis([...rows.flatMap((r) => r.wide), ...points.map((p) => p.weight_kg)], 0, data.child.age_days > 365 ? 2 : 1)
    const hy = heights.length ? niceAxis(heights.map((h) => h.height_cm), 3, 5) : null
    return { rows, points, heights, xMax, ticks, wy, hy }
  }, [data])

  const latest = data?.points.at(-1)
  const prev = data && data.points.length > 1 ? data.points.at(-2) : undefined
  const name = child ? shortName(child.name) : ""
  const verdict = data ? growthVerdict(data) : null
  const altText =
    metric === "weight"
      ? `Biểu đồ cân nặng của ${name} so với vùng thường gặp của bé cùng tuổi.${latest ? ` Cân nặng mới nhất ${formatKg(latest.weight_kg)} kg.` : " Chưa có số đo."}`
      : `Biểu đồ chiều cao của ${name}.${data?.height_points.at(-1) ? ` Chiều cao mới nhất ${formatKg(data.height_points.at(-1)!.height_cm)} cm.` : " Chưa có số đo."}`
  const axis = { fill: "var(--muted-foreground)", fontSize: 13 }
  const xAxis = view && (
    <XAxis
      type="number"
      dataKey="x"
      domain={[0, view.xMax]}
      ticks={view.ticks}
      allowDecimals={false}
      tick={axis}
      label={{ value: "Tuổi (tháng)", position: "insideBottom", offset: -12, ...axis }}
    />
  )

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6">
      <h1 className="sr-only">Tăng trưởng</h1>
      {error && (
        <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
          {error}
        </p>
      )}
      {!data || !view || !child || !verdict ? (
        <Skeleton className="h-72 w-full" aria-busy="true" />
      ) : (
        <>
          <section aria-label="Tóm tắt" className="-mx-4 -mt-6 flex flex-col gap-4 md:mx-0 md:mt-0">
            <div className="flex flex-col items-center gap-3 bg-linear-to-b from-[#e6f9fb] to-transparent px-4 pt-3 pb-2 md:rounded-2xl">
              <div className="flex w-full items-center justify-between">
                <Link href="/" aria-label="Quay lại" className="grid size-11 place-items-center rounded-full border bg-card hover:bg-muted">
                  <ChevronLeft className="size-5" aria-hidden="true" />
                </Link>
                <span className="rounded-full bg-primary px-4 py-1.5 text-sm font-semibold text-primary-foreground">
                  {name}
                </span>
                <Link href="/indices" className="flex min-h-11 items-center rounded-full border bg-card px-4 text-sm font-semibold text-primary hover:bg-muted">
                  + Thêm
                </Link>
              </div>
              <div className="flex items-center justify-center gap-3">
                <div className={`min-w-24 rounded-xl border bg-card p-2.5 text-center shadow-sm ${overdue ? "border-warning/40" : "border-success/40"}`}>
                  <p className="text-xs font-semibold text-muted-foreground">Tiêm chủng</p>
                  <p className={`text-sm font-bold ${overdue ? "text-warning" : "text-success"}`}>{overdue ? `${overdue} mũi trễ` : "Không trễ mũi nào"}</p>
                </div>
                <div className="flex size-24 flex-col items-center justify-center gap-0.5 rounded-full border-[3px] border-primary bg-radial from-white to-[#ccfbf1] shadow-md">
                  <ShieldCheck className="size-8 text-primary" aria-hidden="true" />
                  <span className="text-xs font-bold text-primary">WHO</span>
                </div>
                <div className="min-w-24 rounded-xl border bg-card p-2.5 text-center shadow-sm">
                  <p className="text-xs font-semibold text-muted-foreground">Chiều cao</p>
                  <p className="text-sm font-bold text-info">{data.height_points.at(-1) ? `${formatKg(data.height_points.at(-1)!.height_cm)} cm` : "Chưa có"}</p>
                </div>
              </div>
              <Link href="/profile" className="flex min-h-11 items-center rounded-full border border-primary/30 bg-card px-5 text-sm font-bold text-primary shadow-sm">
                {formatAgeFull(child.birth_date, today)} ›
              </Link>
            </div>
            <div className="flex flex-col gap-3 rounded-2xl border bg-card p-4 max-md:mx-4">
              <MetricTiles data={data} child={child} />
              {latest && <p className="text-muted-foreground">{measurementLine(child.birth_date, today, latest, prev)}</p>}
              <VerdictBanner verdict={verdict} />
              <div className="flex items-center justify-between gap-3">
                <p className="text-sm text-muted-foreground">Cập nhật định kỳ để theo dõi sớm dấu hiệu chững cân.</p>
                <Button asChild className="shrink-0 rounded-full">
                  <Link href="/indices">+ Thêm chỉ số</Link>
                </Button>
              </div>
            </div>
          </section>

          <p className="text-muted-foreground max-md:px-0">Cân nặng của bé so với chuẩn tăng trưởng của WHO.</p>

          <div role="tablist" aria-label="Chọn chỉ số" className="flex gap-2">
            {(["weight", "height"] as const).map((m) => (
              <button
                key={m}
                role="tab"
                aria-selected={metric === m}
                onClick={() => setMetric(m)}
                className={`min-h-11 rounded-full border px-5 font-medium focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none ${
                  metric === m ? "border-primary bg-primary text-primary-foreground" : "bg-card hover:bg-muted"
                }`}
              >
                {m === "weight" ? "Cân nặng" : "Chiều cao"}
              </button>
            ))}
          </div>

          {metric === "weight" ? (
            <section aria-label="Biểu đồ cân nặng" className="flex flex-col gap-3">
              <div role="img" aria-label={altText} className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <ComposedChart margin={{ top: 8, right: 12, bottom: 20, left: 0 }}>
                    <CartesianGrid stroke="var(--border)" vertical={false} />
                    {xAxis}
                    <YAxis
                      type="number"
                      domain={[view.wy.lo, view.wy.hi]}
                      ticks={view.wy.ticks}
                      width={44}
                      tick={axis}
                      label={{ value: "kg", angle: -90, position: "insideLeft", ...axis }}
                    />
                    <Area data={view.rows} dataKey="wide" type="monotone" stroke="none" fill="var(--chart-4)" fillOpacity={0.55} activeDot={false} isAnimationActive={false} />
                    <Area data={view.rows} dataKey="mid" type="monotone" stroke="none" fill="var(--chart-3)" fillOpacity={0.6} activeDot={false} isAnimationActive={false} />
                    <Line data={view.rows} dataKey="median" type="monotone" stroke="var(--chart-5)" strokeWidth={2} strokeDasharray="6 4" dot={false} activeDot={false} isAnimationActive={false} />
                    <Line
                      data={view.points}
                      dataKey="weight_kg"
                      type="monotone"
                      stroke="var(--primary)"
                      strokeWidth={3}
                      dot={(p: { cx?: number; cy?: number; index?: number; payload?: { x: number; weight_kg: number } }) => {
                        const isNew =
                          highlight !== null &&
                          p.payload?.weight_kg === highlight.weight &&
                          Math.abs((p.payload?.x ?? -1) - MONTH(highlight.age)) < 1e-6
                        return (
                          <circle
                            key={p.index}
                            className="recharts-dot"
                            cx={p.cx}
                            cy={p.cy}
                            r={isNew ? 8 : 5}
                            fill="var(--primary)"
                            stroke={isNew ? "var(--warning)" : "var(--card)"}
                            strokeWidth={isNew ? 3 : 2}
                          />
                        )
                      }}
                      activeDot={{ r: 7 }}
                      isAnimationActive={false}
                    />
                  </ComposedChart>
                </ResponsiveContainer>
              </div>
              <ul className="flex flex-col gap-2 text-sm" aria-label="Chú giải biểu đồ">
                <li className="flex items-center gap-2 font-medium">
                  <svg width="30" height="12" aria-hidden="true">
                    <line x1="0" y1="6" x2="30" y2="6" stroke="var(--primary)" strokeWidth="3" />
                    <circle cx="15" cy="6" r="4.5" fill="var(--primary)" />
                  </svg>
                  {name}
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-3 w-[30px] rounded-sm" style={{ background: "var(--chart-3)", opacity: 0.8 }} aria-hidden="true" />
                  Vùng thường gặp nhất (70 trong 100 bé nằm trong vùng này)
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-3 w-[30px] rounded-sm" style={{ background: "var(--chart-4)" }} aria-hidden="true" />
                  Vùng rộng hơn (94 trong 100 bé nằm trong vùng này)
                </li>
                <li className="flex items-center gap-2">
                  <svg width="30" height="12" aria-hidden="true">
                    <line x1="0" y1="6" x2="30" y2="6" stroke="var(--chart-5)" strokeWidth="2" strokeDasharray="6 4" />
                  </svg>
                  Đường giữa (mức trung bình)
                </li>
              </ul>
              <p className="text-sm text-muted-foreground">
                Chấm của bé nằm ngoài vùng màu nghĩa là cân nặng khác nhiều so với đa số bé cùng tuổi. Hãy xem cảnh báo ở trên và hỏi bác sĩ nhi nếu bạn lo lắng.
              </p>
            </section>
          ) : (
            <section aria-label="Biểu đồ chiều cao" className="flex flex-col gap-3">
              {view.heights.length === 0 || !view.hy ? (
                <p className="rounded-xl border bg-card p-4 text-muted-foreground">
                  Chưa có số đo chiều cao của {name}. Hãy nhập chiều cao ở ô “Thêm số đo mới” bên dưới để theo dõi.
                </p>
              ) : (
                <div role="img" aria-label={altText} className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <ComposedChart margin={{ top: 8, right: 12, bottom: 20, left: 0 }}>
                      <CartesianGrid stroke="var(--border)" vertical={false} />
                      {xAxis}
                      <YAxis
                        type="number"
                        domain={[view.hy.lo, view.hy.hi]}
                        ticks={view.hy.ticks}
                        width={44}
                        tick={axis}
                        label={{ value: "cm", angle: -90, position: "insideLeft", ...axis }}
                      />
                      <Line
                        data={view.heights}
                        dataKey="height_cm"
                        type="monotone"
                        stroke="var(--info)"
                        strokeWidth={3}
                        dot={{ r: 5, fill: "var(--info)", stroke: "var(--card)", strokeWidth: 2, className: "recharts-dot" }}
                        activeDot={{ r: 7 }}
                        isAnimationActive={false}
                      />
                    </ComposedChart>
                  </ResponsiveContainer>
                </div>
              )}
              <p className="text-sm text-muted-foreground">
                PediSafe đang lưu chiều cao để theo dõi. Việc so sánh với chuẩn WHO cho chiều cao sẽ được thêm sau, nên hiện chưa có kết luận “bình thường” hay không. Hãy hỏi bác sĩ nhi nếu bạn lo lắng.
              </p>
            </section>
          )}

          <details className="rounded-lg border p-3" open={tableOpen} onToggle={(e) => setTableOpen(e.currentTarget.open)}>
            <summary className="min-h-11 cursor-pointer py-2 font-medium">Bảng số liệu chi tiết</summary>
            <div className="overflow-x-auto">
              {metric === "weight" ? (
                <table className="mt-1 w-full text-left text-sm tabular-nums">
                  <thead>
                    <tr className="text-muted-foreground">
                      <th className="py-1 pr-2 font-medium">Ngày đo</th>
                      <th className="py-1 pr-2 font-medium">Tuổi (tháng)</th>
                      <th className="py-1 pr-2 font-medium">Cân nặng (kg)</th>
                      <th className="py-1 pr-2 font-medium">Z</th>
                      <th className="py-1 font-medium">Bách phân vị</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.points.map((p, i) => (
                      <tr key={`${p.age_days}-${i}`} className={`border-t ${highlight?.age === p.age_days ? "bg-warning-soft font-semibold" : ""}`}>
                        <td className="py-1.5 pr-2">
                          {formatDate(addDays(child.birth_date, p.age_days))}
                          {highlight?.age === p.age_days && <span className="ml-2 text-xs text-warning">Mới</span>}
                        </td>
                        <td className="py-1.5 pr-2">{MONTH(p.age_days).toFixed(1)}</td>
                        <td className="py-1.5 pr-2">{p.weight_kg}</td>
                        <td className="py-1.5 pr-2">{p.z.toFixed(2)}</td>
                        <td className="py-1.5">{p.percentile.toFixed(0)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <table className="mt-1 w-full text-left text-sm tabular-nums">
                  <thead>
                    <tr className="text-muted-foreground">
                      <th className="py-1 pr-2 font-medium">Ngày đo</th>
                      <th className="py-1 pr-2 font-medium">Tuổi (tháng)</th>
                      <th className="py-1 font-medium">Chiều cao (cm)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.height_points.length === 0 && (
                      <tr className="border-t">
                        <td colSpan={3} className="py-2 text-muted-foreground">
                          Chưa có số đo chiều cao.
                        </td>
                      </tr>
                    )}
                    {data.height_points.map((p, i) => (
                      <tr key={`${p.age_days}-${i}`} className="border-t">
                        <td className="py-1.5 pr-2">{formatDate(addDays(child.birth_date, p.age_days))}</td>
                        <td className="py-1.5 pr-2">{MONTH(p.age_days).toFixed(1)}</td>
                        <td className="py-1.5">{p.height_cm}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </details>
        </>
      )}
    </div>
  )
}
