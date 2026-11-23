"use client"

import { Calendar, CircleCheck, Ruler, Scale } from "lucide-react"
import Link from "next/link"
import { useState } from "react"

import { useApp } from "@/components/app-provider"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { VerdictBanner } from "@/components/verdict-banner"
import { addMeasurement } from "@/lib/api"
import { addDays, formatDayMonth, formatKg } from "@/lib/format"
import { growthVerdict } from "@/lib/growth-text"
import { useGrowth } from "@/lib/hooks"
import { useLastSaved } from "@/lib/last-saved"
import type { MeasurementSaved } from "@/lib/types"

type Errors = { weight?: string; height?: string; both?: string }

/** Màn hình riêng để nhập chỉ số (cân nặng, chiều cao). Vào từ trang chủ, trang Tăng trưởng hoặc Hồ sơ. */
export function IndicesForm() {
  const { child, today, refresh } = useApp()
  const { data, reload } = useGrowth()
  const [, setLastSaved] = useLastSaved()
  const [weight, setWeight] = useState("")
  const [height, setHeight] = useState("")
  const [date, setDate] = useState("")
  const [errors, setErrors] = useState<Errors>({})
  const [formError, setFormError] = useState<string | null>(null)
  const [saved, setSaved] = useState<{ text: string; warned: boolean } | null>(null)
  const [saving, setSaving] = useState(false)

  const lastW = data?.points.at(-1)
  const lastH = data?.height_points.at(-1)
  const num = (v: string) => Number(v.replace(",", "."))

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    setSaved(null)
    setFormError(null)
    const next: Errors = {}
    const w = weight.trim() ? num(weight) : null
    const h = height.trim() ? num(height) : null
    if (w === null && h === null) next.both = "Nhập cân nặng hoặc chiều cao (hoặc cả hai)."
    if (w !== null && (Number.isNaN(w) || w <= 0.3 || w > 40)) next.weight = "Nhập cân nặng từ 0,4 đến 40 kg, ví dụ 9,6."
    if (h !== null && (Number.isNaN(h) || h < 30 || h > 140)) next.height = "Nhập chiều cao từ 30 đến 140 cm, ví dụ 76,5."
    setErrors(next)
    if (Object.keys(next).length || !child) return
    setSaving(true)
    try {
      const r: MeasurementSaved = await addMeasurement(child.id, { weightKg: w, heightCm: h }, date || today, today)
      const parts: string[] = []
      if (r.weight_kg !== null) parts.push(`${r.replaced ? "Đã cập nhật số đo trong ngày" : "Đã lưu"} ${r.weight_kg} kg`)
      if (r.height_cm !== null)
        parts.push(r.weight_kg !== null ? `chiều cao ${r.height_cm} cm` : `${r.height_replaced ? "Đã cập nhật chiều cao trong ngày" : "Đã lưu chiều cao"} ${r.height_cm} cm`)
      setSaved({
        text: `${parts.join(" và ")}. Biểu đồ và bảng số liệu đã cập nhật.`,
        warned: Boolean(r.case_id),
      })
      setLastSaved({ childId: child.id, age: r.age_days, weight: r.weight_kg, metric: r.weight_kg !== null ? "weight" : "height", at: Date.now() })
      setWeight("")
      setHeight("")
      await reload()
      refresh()
    } catch (err) {
      setFormError((err as Error).message)
    } finally {
      setSaving(false)
    }
  }

  const field = (
    id: string,
    label: string,
    unit: string,
    icon: React.ReactNode,
    value: string,
    set: (v: string) => void,
    placeholder: string,
    error: string | undefined,
    hint: string | null,
  ) => (
    <div className="flex flex-col gap-2 rounded-2xl border bg-card p-4">
      <Label htmlFor={id} className="flex items-center gap-2 text-base font-semibold">
        {icon}
        {label}
      </Label>
      <div className="flex items-center gap-3">
        <Input
          id={id}
          inputMode="decimal"
          autoComplete="off"
          placeholder={placeholder}
          value={value}
          onChange={(e) => set(e.target.value)}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? `${id}-error` : undefined}
          className="h-14 text-xl"
        />
        <span className="w-8 text-lg text-muted-foreground">{unit}</span>
      </div>
      {error && (
        <p id={`${id}-error`} className="text-sm text-destructive">
          {error}
        </p>
      )}
      {hint && <p className="text-sm text-muted-foreground">{hint}</p>}
    </div>
  )

  return (
    <form id="them-so-do" onSubmit={submit} noValidate className="flex flex-col gap-4">
      {field(
        "weight",
        "Cân nặng",
        "kg",
        <Scale className="size-5 text-primary" aria-hidden="true" />,
        weight,
        setWeight,
        "Ví dụ 9,6",
        errors.weight,
        lastW && child ? `Lần đo gần nhất: ${formatKg(lastW.weight_kg)} kg (${formatDayMonth(addDays(child.birth_date, lastW.age_days))})` : "Chưa có số đo cân nặng.",
      )}
      {field(
        "height",
        "Chiều cao",
        "cm",
        <Ruler className="size-5 text-info" aria-hidden="true" />,
        height,
        setHeight,
        "Ví dụ 76,5",
        errors.height,
        lastH && child ? `Lần đo gần nhất: ${formatKg(lastH.height_cm)} cm (${formatDayMonth(addDays(child.birth_date, lastH.age_days))})` : "Chưa có số đo chiều cao.",
      )}
      <div className="flex flex-col gap-2 rounded-2xl border bg-card p-4">
        <Label htmlFor="measured-on" className="flex items-center gap-2 text-base font-semibold">
          <Calendar className="size-5 text-muted-foreground" aria-hidden="true" />
          Ngày đo
        </Label>
        <Input id="measured-on" type="date" value={date || today} onChange={(e) => setDate(e.target.value)} className="h-14 text-lg" />
      </div>
      {errors.both && (
        <p role="alert" className="text-sm text-destructive">
          {errors.both}
        </p>
      )}
      {formError && <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">{formError}</p>}
      <Button type="submit" size="lg" disabled={saving} className="h-14 rounded-full text-base">
        {saving ? "Đang lưu…" : "Lưu số đo"}
      </Button>

      <div aria-live="polite" className="empty:hidden">
        {saved && (
          <div className="flex flex-col gap-3 rounded-2xl border-2 border-success/40 bg-success-soft p-4">
            <p className="flex items-start gap-2 font-semibold text-success">
              <CircleCheck className="mt-0.5 size-5 shrink-0" aria-hidden="true" />
              {saved.text}
            </p>
            {data && growthVerdict(data).tone !== "neutral" && <VerdictBanner verdict={growthVerdict(data)} />}
            {saved.warned && <p className="font-medium text-warning">Cân nặng có cảnh báo nên PediSafe đã gửi thông tin cho bác sĩ.</p>}
            <div className="flex flex-wrap gap-2">
              <Button asChild>
                <Link href="/growth">Xem biểu đồ</Link>
              </Button>
              <Button asChild variant="outline">
                <Link href="/">Về trang chủ</Link>
              </Button>
            </div>
          </div>
        )}
      </div>
    </form>
  )
}
