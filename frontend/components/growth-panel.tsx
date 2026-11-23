"use client"

import { useMemo, useRef, useState } from "react"
import { Area, CartesianGrid, ComposedChart, Line, ResponsiveContainer, XAxis, YAxis } from "recharts"

import { useApp } from "@/components/app-provider"
import { ChildLine } from "@/components/child-line"
import { MetricTiles } from "@/components/metric-tiles"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Skeleton } from "@/components/ui/skeleton"
import { VerdictBanner } from "@/components/verdict-banner"
import { addMeasurement } from "@/lib/api"
import { addDays, formatDate, formatKg, shortName } from "@/lib/format"
import { growthVerdict, measurementLine } from "@/lib/growth-text"
import { useGrowth } from "@/lib/hooks"
import type { MeasurementSaved } from "@/lib/types"

const DAYS_PER_MONTH = 30.4375
const MONTH = (days: number) => days / DAYS_PER_MONTH
type Metric = "weight" | "height"

function niceAxis(values: number[], pad: number, step: number) {
  const lo = Math.floor((Math.min(...values) - pad) / step) * step
  const hi = Math.ceil((Math.max(...values) + pad) / step) * step
  return { lo, hi, ticks: Array.from({ length: Math.floor((hi - lo) / step) + 1 }, (_, i) => lo + i * step) }
}

export function GrowthPanel() {
  const { child, today, refresh } = useApp()
  const { data, error, reload } = useGrowth()
  const [metric, setMetric] = useState<Metric>("weight")
  const [highlight, setHighlight] = useState<{ age: number; weight: number } | null>(null) // số đo cân nặng vừa lưu
  const [tableOpen, setTableOpen] = useState(false)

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
      <div>
        <h1 className="font-heading text-2xl font-bold">Tăng trưởng</h1>
        <p className="text-muted-foreground">
          <ChildLine />
        </p>
        <p className="text-muted-foreground">Cân nặng của bé so với chuẩn tăng trưởng của WHO.</p>
      </div>
      {error && (
        <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
          {error}
        </p>
      )}
      {!data || !view || !child || !verdict ? (
        <Skeleton className="h-72 w-full" aria-busy="true" />
      ) : (
        <>
          <section aria-label="Tóm tắt" className="flex flex-col gap-3">
            <MetricTiles data={data} child={child} />
            {latest && <p className="text-muted-foreground">{measurementLine(child.birth_date, today, latest, prev)}</p>}
            <VerdictBanner verdict={verdict} />
          </section>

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

          <MeasurementForm
            onSaved={(r) => {
              if (r.weight_kg !== null) setHighlight({ age: r.age_days, weight: r.weight_kg })
              setMetric(r.weight_kg !== null ? "weight" : "height")
              setTableOpen(true)
              reload()
              refresh()
            }}
          />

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

function MeasurementForm({ onSaved }: { onSaved: (r: MeasurementSaved) => void }) {
  const { child, today } = useApp()
  const [weight, setWeight] = useState("")
  const [height, setHeight] = useState("")
  const [date, setDate] = useState("")
  const [errors, setErrors] = useState<{ weight?: string; height?: string; both?: string }>({})
  const [formError, setFormError] = useState<string | null>(null)
  const [saved, setSaved] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)
  const msgRef = useRef<HTMLDivElement>(null)

  const num = (v: string) => Number(v.replace(",", "."))

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    setSaved(null)
    setFormError(null)
    const next: typeof errors = {}
    const w = weight.trim() ? num(weight) : null
    const h = height.trim() ? num(height) : null
    if (w === null && h === null) next.both = "Nhập cân nặng hoặc chiều cao (hoặc cả hai)."
    if (w !== null && (Number.isNaN(w) || w <= 0.3 || w > 40)) next.weight = "Nhập cân nặng từ 0,4 đến 40 kg, ví dụ 9,6."
    if (h !== null && (Number.isNaN(h) || h < 30 || h > 140)) next.height = "Nhập chiều cao từ 30 đến 140 cm, ví dụ 76,5."
    setErrors(next)
    if (Object.keys(next).length || !child) return
    setSaving(true)
    try {
      const r = await addMeasurement(child.id, { weightKg: w, heightCm: h }, date || today, today)
      const parts: string[] = []
      if (r.weight_kg !== null) parts.push(`${r.replaced ? "Đã cập nhật số đo trong ngày" : "Đã lưu"} ${r.weight_kg} kg`)
      if (r.height_cm !== null)
        parts.push(r.weight_kg !== null ? `chiều cao ${r.height_cm} cm` : `${r.height_replaced ? "Đã cập nhật chiều cao trong ngày" : "Đã lưu chiều cao"} ${r.height_cm} cm`)
      setSaved(
        `${parts.join(" và ")}. Biểu đồ và bảng số liệu đã cập nhật.` +
          (r.case_id ? " Cân nặng có cảnh báo nên PediSafe đã gửi thông tin cho bác sĩ." : ""),
      )
      setWeight("")
      setHeight("")
      onSaved(r)
      requestAnimationFrame(() => msgRef.current?.scrollIntoView({ block: "nearest", behavior: "smooth" }))
    } catch (err) {
      setFormError((err as Error).message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <form id="them-so-do" onSubmit={submit} noValidate className="flex scroll-mt-24 flex-col gap-3 rounded-xl border bg-card p-4">
      <p className="font-heading font-semibold">Thêm số đo mới</p>
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="weight">Cân nặng (kg)</Label>
          <Input
            id="weight"
            inputMode="decimal"
            autoComplete="off"
            placeholder="Ví dụ 9,6"
            value={weight}
            onChange={(e) => setWeight(e.target.value)}
            aria-invalid={errors.weight ? true : undefined}
            aria-describedby={errors.weight ? "weight-error" : undefined}
          />
          {errors.weight && (
            <p id="weight-error" className="text-sm text-destructive">
              {errors.weight}
            </p>
          )}
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="height">Chiều cao (cm)</Label>
          <Input
            id="height"
            inputMode="decimal"
            autoComplete="off"
            placeholder="Ví dụ 76,5"
            value={height}
            onChange={(e) => setHeight(e.target.value)}
            aria-invalid={errors.height ? true : undefined}
            aria-describedby={errors.height ? "height-error" : undefined}
          />
          {errors.height && (
            <p id="height-error" className="text-sm text-destructive">
              {errors.height}
            </p>
          )}
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="measured-on">Ngày đo</Label>
          <Input id="measured-on" type="date" value={date || today} onChange={(e) => setDate(e.target.value)} />
        </div>
      </div>
      {errors.both && (
        <p role="alert" className="text-sm text-destructive">
          {errors.both}
        </p>
      )}
      <div ref={msgRef} aria-live="polite" className="scroll-mb-28 empty:hidden">
        {saved && <p className="rounded-lg bg-success-soft p-3 font-medium text-success">{saved}</p>}
        {formError && <p className="rounded-lg bg-destructive/10 p-3 text-destructive">{formError}</p>}
      </div>
      <Button type="submit" disabled={saving} className="sm:w-fit">
        {saving ? "Đang lưu…" : "Lưu số đo"}
      </Button>
    </form>
  )
}
