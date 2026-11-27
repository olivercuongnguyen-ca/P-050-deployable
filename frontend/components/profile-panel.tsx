"use client"

import Link from "next/link"

import { useApp } from "@/components/app-provider"
import { initialOf } from "@/components/profile-menu"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import { addDays, formatAgeFull, formatDate, formatKg, sexLabel, shortName } from "@/lib/format"
import { useGrowth, useVaccines } from "@/lib/hooks"

/** Hồ sơ của bé đang xem: thông tin cơ bản + chỉ số mới nhất + tóm tắt tiêm chủng. Chỗ để thêm các thông tin sức khỏe khác sau này. */
export function ProfilePanel() {
  const { child, today } = useApp()
  const { data: growth } = useGrowth()
  const { data: vaccines } = useVaccines()
  if (!child || !today) return <Skeleton className="h-64 w-full" aria-busy="true" />

  const weight = growth?.points.at(-1)
  const height = growth?.height_points.at(-1)
  const required = vaccines?.filter((v) => !v.optional && v.status !== "not_needed") ?? []
  const done = required.filter((v) => v.status === "done").length
  const overdue = vaccines?.filter((v) => v.status === "overdue").length ?? 0

  const row = (label: string, value: React.ReactNode) => (
    <div className="flex items-baseline justify-between gap-4 border-b py-3 last:border-0">
      <dt className="text-muted-foreground">{label}</dt>
      <dd className="text-right font-medium">{value}</dd>
    </div>
  )

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6">
      <h1 className="font-heading text-2xl font-bold">Hồ sơ của bé</h1>

      <section aria-label="Thông tin cơ bản" className="flex items-center gap-4 rounded-2xl border bg-card p-4">
        <span aria-hidden="true" className="grid size-16 shrink-0 place-items-center rounded-full bg-primary font-heading text-3xl font-bold text-primary-foreground">
          {initialOf(child.name)}
        </span>
        <div>
          <p className="font-heading text-xl font-semibold">{shortName(child.name)}</p>
          <p className="text-muted-foreground">
            {sexLabel(child.sex)} · {formatAgeFull(child.birth_date, today)}
          </p>
        </div>
      </section>

      <section aria-label="Chi tiết" className="rounded-2xl border bg-card px-4">
        <dl>
          {row("Ngày sinh", formatDate(child.birth_date))}
          {row(
            "Cân nặng mới nhất",
            weight ? `${formatKg(weight.weight_kg)} kg · ${formatDate(addDays(child.birth_date, weight.age_days))}` : "Chưa có số đo",
          )}
          {row(
            "Chiều cao mới nhất",
            height ? `${formatKg(height.height_cm)} cm · ${formatDate(addDays(child.birth_date, height.age_days))}` : "Chưa có số đo",
          )}
          {row("Tiêm chủng", vaccines ? `${done}/${required.length} mũi miễn phí${overdue ? ` · ${overdue} quá hạn` : ""}` : "Đang tải…")}
        </dl>
      </section>

      <div className="flex flex-wrap gap-2">
        <Button asChild>
          <Link href="/indices">Cập nhật chỉ số</Link>
        </Button>
        <Button asChild variant="outline">
          <Link href="/vaccines">Xem sổ tiêm chủng</Link>
        </Button>
        <Button asChild variant="outline">
          <Link href="/profile/new">Thêm bé</Link>
        </Button>
      </div>

      <p className="text-sm text-muted-foreground">Thông tin sức khỏe khác (dị ứng, tiền sử bệnh…) sẽ được thêm vào hồ sơ này sau.</p>
    </div>
  )
}
