"use client"

import { Baby, Calendar } from "lucide-react"
import Link from "next/link"
import { useRouter } from "next/navigation"
import { useState } from "react"

import { useApp } from "@/components/app-provider"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { addChild } from "@/lib/api"
import { addDays } from "@/lib/format"

type Errors = { name?: string; birth?: string }

/** Màn hình thêm hồ sơ bé: tên, giới tính (để dùng đúng bảng WHO), ngày sinh. */
export function AddChildForm() {
  const { today, setChildId, refresh } = useApp()
  const router = useRouter()
  const [name, setName] = useState("")
  const [sex, setSex] = useState<"girls" | "boys">("girls")
  const [birth, setBirth] = useState("")
  const [errors, setErrors] = useState<Errors>({})
  const [formError, setFormError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)
  const minBirth = today ? addDays(today, -1856) : undefined

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    setFormError(null)
    const next: Errors = {}
    if (!name.trim()) next.name = "Nhập tên hoặc biệt danh của bé."
    if (!birth) next.birth = "Chọn ngày sinh của bé."
    else if (today && birth > today) next.birth = "Ngày sinh không được ở tương lai."
    else if (minBirth && birth < minBirth) next.birth = "PediSafe hiện hỗ trợ bé từ 0 đến 5 tuổi."
    setErrors(next)
    if (Object.keys(next).length || !today) return
    setSaving(true)
    try {
      const created = await addChild({ name: name.trim(), sex, birthDate: birth }, today)
      setChildId(created.id)
      refresh()
      router.push("/profile")
    } catch (err) {
      setFormError((err as Error).message)
      setSaving(false)
    }
  }

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6">
      <h1 className="font-heading text-2xl font-bold">Thêm bé</h1>
      <form onSubmit={submit} noValidate className="flex flex-col gap-4">
        <div className="flex flex-col gap-2 rounded-2xl border bg-card p-4">
          <Label htmlFor="child-name" className="flex items-center gap-2 text-base font-semibold">
            <Baby className="size-5 text-primary" aria-hidden="true" />
            Tên của bé
          </Label>
          <Input
            id="child-name"
            autoComplete="off"
            maxLength={60}
            placeholder="Ví dụ Bé Minh"
            value={name}
            onChange={(e) => setName(e.target.value)}
            aria-invalid={errors.name ? true : undefined}
            aria-describedby={errors.name ? "child-name-error" : undefined}
            className="h-14 text-lg"
          />
          {errors.name && (
            <p id="child-name-error" className="text-sm text-destructive">
              {errors.name}
            </p>
          )}
        </div>

        <fieldset className="flex flex-col gap-2 rounded-2xl border bg-card p-4">
          <legend className="px-1 text-base font-semibold">Giới tính</legend>
          <div role="radiogroup" aria-label="Giới tính" className="grid grid-cols-2 gap-3">
            {(
              [
                ["girls", "Bé gái"],
                ["boys", "Bé trai"],
              ] as const
            ).map(([value, label]) => (
              <button
                key={value}
                type="button"
                role="radio"
                aria-checked={sex === value}
                onClick={() => setSex(value)}
                className={`h-14 rounded-xl border text-base font-semibold transition-colors focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none ${
                  sex === value ? "border-primary bg-secondary text-primary" : "hover:bg-muted"
                }`}
              >
                {label}
              </button>
            ))}
          </div>
          <p className="text-sm text-muted-foreground">Dùng để chọn đúng bảng chuẩn tăng trưởng WHO.</p>
        </fieldset>

        <div className="flex flex-col gap-2 rounded-2xl border bg-card p-4">
          <Label htmlFor="child-birth" className="flex items-center gap-2 text-base font-semibold">
            <Calendar className="size-5 text-muted-foreground" aria-hidden="true" />
            Ngày sinh
          </Label>
          <Input
            id="child-birth"
            type="date"
            min={minBirth}
            max={today || undefined}
            value={birth}
            onChange={(e) => setBirth(e.target.value)}
            aria-invalid={errors.birth ? true : undefined}
            aria-describedby={errors.birth ? "child-birth-error" : undefined}
            className="h-14 text-lg"
          />
          {errors.birth && (
            <p id="child-birth-error" className="text-sm text-destructive">
              {errors.birth}
            </p>
          )}
        </div>

        {formError && (
          <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
            {formError}
          </p>
        )}
        <div className="flex flex-wrap gap-2">
          <Button type="submit" size="lg" disabled={saving} className="h-14 flex-1 rounded-full text-base">
            {saving ? "Đang lưu…" : "Lưu hồ sơ"}
          </Button>
          <Button asChild variant="outline" size="lg" className="h-14 rounded-full text-base">
            <Link href="/profile">Hủy</Link>
          </Button>
        </div>
      </form>
    </div>
  )
}
