"use client"

import { useMemo, useRef, useState } from "react"
import { Area, CartesianGrid, ComposedChart, Line, ResponsiveContainer, XAxis, YAxis } from "recharts"

import { useApp } from "@/components/app-provider"
import { ChildLine } from "@/components/child-line"
import { VerdictBanner } from "@/components/verdict-banner"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Skeleton } from "@/components/ui/skeleton"
import { addMeasurement } from "@/lib/api"
import { addDays, formatDate, formatDayMonth, formatKg, shortName } from "@/lib/format"
import { changeText, growthVerdict, percentileSentence } from "@/lib/growth-text"
import { useGrowth } from "@/lib/hooks"
import type { MeasurementSaved } from "@/lib/types"

const DAYS_PER_MONTH = 30.4375
const MONTH = (days: number) => days / DAYS_PER_MONTH

export function GrowthPanel() {
  const { child, refresh } = useApp()
  const { data, error, reload } = useGrowth()
  const [highlight, setHighlight] = useState<{ age: number; weight: number } | null>(null) // số đo vừa lưu
  const [tableOpen, setTableOpen] = useState(false)

  const view = useMemo(() => {
    if (!data) return null
    const ageNow = MONTH(data.child.age_days)
    const xMax = Math.min(60, Math.max(12, Math.ceil((ageNow + 6) / 6) * 6))
    // Hai vùng màu thay cho 5 đường: P3–P97 (94 trong 100 bé) và P15–P85 (70 trong 100 bé), cộng đường giữa.
    const rows = data.ages_days
      .map((d, i) => ({
        x: MONTH(d),
        wide: [data.curves["3"][i], data.curves["97"][i]] as [number, number],
        mid: [data.curves["15"][i], data.curves["85"][i]] as [number, number],
        median: data.curves["50"][i],
      }))
      .filter((r) => r.x <= xMax)
    const points = data.points.map((p) => ({ x: MONTH(p.age_days), weight_kg: p.weight_kg }))
    const step = xMax <= 12 ? 1 : xMax <= 36 ? 3 : 6
    const ticks = Array.from({ length: Math.floor(xMax / step) + 1 }, (_, i) => i * step)
    const ys = [...rows.flatMap((r) => r.wide), ...points.map((p) => p.weight_kg)]
    const yMin = Math.floor(Math.min(...ys))
    const yMax = Math.ceil(Math.max(...ys))
    const yStep = yMax - yMin > 10 ? 2 : 1
    const yTicks = Array.from({ length: Math.floor((yMax - yMin) / yStep) + 1 }, (_, i) => yMin + i * yStep)
    return { rows, points, xMax, ticks, yMin, yMax, yTicks }
  }, [data])

  const latest = data?.points.at(-1)
  const prev = data && data.points.length > 1 ? data.points.at(-2) : undefined
  const diff = latest && prev ? latest.weight_kg - prev.weight_kg : null
  const name = child ? shortName(child.name) : ""
  const altText = data
    ? latest
      ? `Biểu đồ cân nặng của ${name} so với vùng thường gặp của bé cùng tuổi. ${percentileSentence(latest.percentile)}`
      : `Biểu đồ chuẩn WHO. ${name} chưa có số đo.`
    : "Đang tải biểu đồ"

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6">
      <div>
        <h1 className="font-heading text-2xl font-bold">Tăng trưởng</h1>
        <p className="text-muted-foreground"><ChildLine /></p>
        <p className="text-muted-foreground">Cân nặng của bé so với chuẩn tăng trưởng của WHO.</p>
      </div>
      {error && (
        <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
          {error}
        </p>
      )}
      {!data || !view || !child ? (
        <Skeleton className="h-72 w-full" aria-busy="true" />
      ) : (
        <>
          <section aria-label="Tóm tắt" className="flex flex-col gap-3">
            {latest && (
              <div className="rounded-xl border bg-card p-4">
                <p className="flex items-baseline gap-2 tabular-nums">
                  <span className="font-heading text-4xl font-bold">{formatKg(latest.weight_kg)}</span>
                  <span className="text-lg text-muted-foreground">kg</span>
                </p>
                <p className="text-muted-foreground">
                  Đo ngày {formatDayMonth(addDays(child.birth_date, latest.age_days))}
                  {diff !== null && (
                    <>
                      {" "}
                      · {changeText(diff)}
                    </>
                  )}
                </p>
                <p className="mt-2">{percentileSentence(latest.percentile)}</p>
              </div>
            )}
            <VerdictBanner verdict={growthVerdict(data)} />
          </section>

          <section aria-label="Biểu đồ" className="flex flex-col gap-3">
            <div role="img" aria-label={altText} className="h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart margin={{ top: 8, right: 12, bottom: 20, left: 0 }}>
                  <CartesianGrid stroke="var(--border)" vertical={false} />
                  <XAxis
                    type="number"
                    dataKey="x"
                    domain={[0, view.xMax]}
                    ticks={view.ticks}
                    allowDecimals={false}
                    tick={{ fill: "var(--muted-foreground)", fontSize: 13 }}
                    label={{ value: "Tuổi (tháng)", position: "insideBottom", offset: -12, fill: "var(--muted-foreground)", fontSize: 13 }}
                  />
                  <YAxis
                    type="number"
                    domain={[view.yMin, view.yMax]}
                    ticks={view.yTicks}
                    width={44}
                    tick={{ fill: "var(--muted-foreground)", fontSize: 13 }}
                    label={{ value: "kg", angle: -90, position: "insideLeft", fill: "var(--muted-foreground)", fontSize: 13 }}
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

          <MeasurementForm
            onSaved={(r) => {
              setHighlight({ age: r.age_days, weight: r.weight_kg })
              setTableOpen(true)
              reload()
              refresh()
            }}
          />

          <details className="rounded-lg border p-3" open={tableOpen} onToggle={(e) => setTableOpen(e.currentTarget.open)}>
            <summary className="min-h-11 cursor-pointer py-2 font-medium">Bảng số liệu chi tiết</summary>
            <div className="overflow-x-auto">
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
  const [date, setDate] = useState("")
  const [fieldError, setFieldError] = useState<string | null>(null)
  const [formError, setFormError] = useState<string | null>(null)
  const [saved, setSaved] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)
  const msgRef = useRef<HTMLDivElement>(null)

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    setSaved(null)
    setFormError(null)
    const kg = Number(weight.replace(",", "."))
    if (!weight.trim() || Number.isNaN(kg) || kg <= 0.3 || kg > 40) {
      setFieldError("Nhập cân nặng từ 0,4 đến 40 kg, ví dụ 9,6.")
      return
    }
    setFieldError(null)
    if (!child) return
    setSaving(true)
    try {
      const r = await addMeasurement(child.id, kg, date || today, today)
      setSaved(
        `${r.replaced ? "Đã cập nhật số đo trong ngày" : "Đã lưu"} ${r.weight_kg} kg — bách phân vị ${r.percentile.toFixed(0)} so với trẻ cùng tuổi. Biểu đồ và bảng số liệu bên trên/dưới đã cập nhật.`,
      )
      setWeight("")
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
      <div className="grid gap-3 sm:grid-cols-2">
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="weight">Cân nặng (kg)</Label>
          <Input
            id="weight"
            inputMode="decimal"
            autoComplete="off"
            placeholder="Ví dụ 9,6"
            value={weight}
            onChange={(e) => setWeight(e.target.value)}
            aria-invalid={fieldError ? true : undefined}
            aria-describedby={fieldError ? "weight-error" : undefined}
          />
          {fieldError && (
            <p id="weight-error" className="text-sm text-destructive">
              {fieldError}
            </p>
          )}
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="measured-on">Ngày đo</Label>
          <Input id="measured-on" type="date" value={date || today} onChange={(e) => setDate(e.target.value)} />
        </div>
      </div>
      <div ref={msgRef} aria-live="polite" className="scroll-mb-24 empty:hidden">
        {saved && <p className="rounded-lg bg-success-soft p-3 font-medium text-success">{saved}</p>}
        {formError && <p className="rounded-lg bg-destructive/10 p-3 text-destructive">{formError}</p>}
      </div>
      <Button type="submit" disabled={saving} className="sm:w-fit">
        {saving ? "Đang lưu…" : "Lưu số đo"}
      </Button>
    </form>
  )
}
