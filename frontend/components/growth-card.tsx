"use client"

import { ChartLine, TriangleAlert } from "lucide-react"
import { useCallback, useEffect, useMemo, useRef, useState } from "react"
import { CartesianGrid, ComposedChart, Line, ResponsiveContainer, XAxis, YAxis } from "recharts"

import { useApp } from "@/components/app-provider"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Skeleton } from "@/components/ui/skeleton"
import { addMeasurement, getGrowthChart } from "@/lib/api"
import { formatDate } from "@/lib/format"
import type { GrowthChartData, MeasurementSaved } from "@/lib/types"

const DAYS_PER_MONTH = 30.4375
const MONTH = (days: number) => days / DAYS_PER_MONTH

// Kiểu nét khác nhau để phân biệt đường mà không chỉ dựa vào màu.
const CURVES = [
  { key: "p97", label: "P97", dash: "6 4", color: "var(--chart-3)", width: 1.5 },
  { key: "p85", label: "P85", dash: "2 3", color: "var(--chart-2)", width: 1.5 },
  { key: "p50", label: "P50 (trung vị)", dash: undefined, color: "var(--chart-5)", width: 2 },
  { key: "p15", label: "P15", dash: "2 3", color: "var(--chart-2)", width: 1.5 },
  { key: "p3", label: "P3", dash: "6 4", color: "var(--chart-3)", width: 1.5 },
] as const

export function GrowthCard() {
  const { child, today, ready, version, refresh } = useApp()
  const [data, setData] = useState<GrowthChartData | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [highlight, setHighlight] = useState<{ age: number; weight: number } | null>(null) // số đo vừa lưu
  const [tableOpen, setTableOpen] = useState(false)
  const childId = child?.id
  const seq = useRef(0) // chỉ nhận kết quả của lần gọi mới nhất (tránh phản hồi cũ ghi đè)

  const load = useCallback(() => {
    if (!childId || !today) return Promise.resolve()
    const mine = ++seq.current
    return getGrowthChart(childId, today)
      .then((d) => {
        if (mine !== seq.current) return
        setData(d)
        setError(null)
      })
      .catch((e: Error) => {
        if (mine === seq.current) setError(e.message)
      })
  }, [childId, today])

  useEffect(() => {
    load()
  }, [load, version])

  const view = useMemo(() => {
    if (!data) return null
    const ageNow = MONTH(data.child.age_days)
    const xMax = Math.min(60, Math.max(12, Math.ceil((ageNow + 6) / 6) * 6))
    const rows = data.ages_days
      .map((d, i) => ({
        x: MONTH(d),
        p3: data.curves["3"][i],
        p15: data.curves["15"][i],
        p50: data.curves["50"][i],
        p85: data.curves["85"][i],
        p97: data.curves["97"][i],
      }))
      .filter((r) => r.x <= xMax)
    const points = data.points.map((p) => ({ x: MONTH(p.age_days), weight_kg: p.weight_kg }))
    const step = xMax <= 12 ? 1 : xMax <= 36 ? 3 : 6
    const ticks = Array.from({ length: Math.floor(xMax / step) + 1 }, (_, i) => i * step)
    const ys = [...rows.flatMap((r) => [r.p3, r.p97]), ...points.map((p) => p.weight_kg)]
    const yMin = Math.floor(Math.min(...ys))
    const yMax = Math.ceil(Math.max(...ys))
    const yStep = yMax - yMin > 10 ? 2 : 1
    const yTicks = Array.from({ length: Math.floor((yMax - yMin) / yStep) + 1 }, (_, i) => yMin + i * yStep)
    return { rows, points, xMax, ticks, yMin, yMax, yTicks }
  }, [data])

  const latest = data?.points.at(-1)
  const altText = data
    ? latest
      ? `Biểu đồ cân nặng theo tuổi của ${data.child.name} so với chuẩn WHO. ${data.summary ?? ""}`
      : `Biểu đồ chuẩn WHO. ${data.child.name} chưa có số đo.`
    : "Đang tải biểu đồ"

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <ChartLine className="size-5 text-primary" aria-hidden="true" />
          Tăng trưởng
        </CardTitle>
        <CardDescription>Cân nặng theo tuổi so với chuẩn tăng trưởng của WHO.</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-5">
        {error && (
          <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
            {error}
          </p>
        )}
        {!ready || !data || !view ? (
          <Skeleton className="h-72 w-full" aria-busy="true" />
        ) : (
          <>
            {data.flags.length > 0 && (
              <div role="status" className="flex flex-col gap-2 rounded-xl bg-warning-soft p-4 text-warning">
                {data.flags.map((f) => (
                  <p key={f.code} className="flex items-start gap-2 font-medium">
                    <TriangleAlert className="mt-0.5 size-5 shrink-0" aria-hidden="true" />
                    {f.message}
                  </p>
                ))}
                <p className="text-sm font-normal">Đây là cảnh báo sàng lọc, không phải chẩn đoán. Hãy trao đổi với bác sĩ nhi.</p>
              </div>
            )}

            {data.summary ? (
              <p className="text-lg font-semibold tabular-nums">
                {data.summary} <span className="text-base font-normal text-muted-foreground">(Z = {latest?.z.toFixed(2)})</span>
              </p>
            ) : (
              <p className="text-muted-foreground">Chưa có số đo nào tính đến ngày {formatDate(today)}. Hãy thêm số đo đầu tiên.</p>
            )}

            <div role="img" aria-label={altText} className="h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart margin={{ top: 8, right: 12, bottom: 20, left: 0 }}>
                  <CartesianGrid stroke="var(--border)" strokeDasharray="0" vertical={false} />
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
                  {CURVES.map((c) => (
                    <Line
                      key={c.key}
                      data={view.rows}
                      dataKey={c.key}
                      type="monotone"
                      stroke={c.color}
                      strokeWidth={c.width}
                      strokeDasharray={c.dash}
                      dot={false}
                      activeDot={false}
                      isAnimationActive={false}
                    />
                  ))}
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

            <ul className="flex flex-wrap gap-x-4 gap-y-2 text-sm" aria-label="Chú giải biểu đồ">
              <li className="flex items-center gap-2 font-medium">
                <svg width="28" height="10" aria-hidden="true">
                  <line x1="0" y1="5" x2="28" y2="5" stroke="var(--primary)" strokeWidth="3" />
                  <circle cx="14" cy="5" r="4" fill="var(--primary)" />
                </svg>
                {data.child.name}
              </li>
              {CURVES.slice().reverse().map((c) => (
                <li key={c.key} className="flex items-center gap-2 text-muted-foreground">
                  <svg width="28" height="10" aria-hidden="true">
                    <line x1="0" y1="5" x2="28" y2="5" stroke={c.color} strokeWidth={c.width} strokeDasharray={c.dash} />
                  </svg>
                  {c.label}
                </li>
              ))}
            </ul>

            <MeasurementForm
              onSaved={(r) => {
                setHighlight({ age: r.age_days, weight: r.weight_kg })
                setTableOpen(true)
                load()
                refresh()
              }}
            />

            <details className="rounded-lg border p-3" open={tableOpen} onToggle={(e) => setTableOpen(e.currentTarget.open)}>
              <summary className="cursor-pointer font-medium">Xem bảng số liệu</summary>
              <table className="mt-3 w-full text-left text-sm tabular-nums">
                <thead>
                  <tr className="text-muted-foreground">
                    <th className="py-1 pr-2 font-medium">Tuổi (tháng)</th>
                    <th className="py-1 pr-2 font-medium">Cân nặng (kg)</th>
                    <th className="py-1 pr-2 font-medium">Z</th>
                    <th className="py-1 font-medium">Bách phân vị</th>
                  </tr>
                </thead>
                <tbody>
                  {data.points.map((p, i) => (
                    <tr
                      key={`${p.age_days}-${i}`}
                      className={`border-t ${highlight?.age === p.age_days ? "bg-warning-soft font-semibold" : ""}`}
                    >
                      <td className="py-1.5 pr-2">
                        {MONTH(p.age_days).toFixed(1)}
                        {highlight?.age === p.age_days && <span className="ml-2 text-xs text-warning">Mới</span>}
                      </td>
                      <td className="py-1.5 pr-2">{p.weight_kg}</td>
                      <td className="py-1.5 pr-2">{p.z.toFixed(2)}</td>
                      <td className="py-1.5">{p.percentile.toFixed(0)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </details>

          </>
        )}
      </CardContent>
    </Card>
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
    <form onSubmit={submit} noValidate className="flex flex-col gap-3 rounded-xl border p-4">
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
