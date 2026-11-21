"use client"

import { useApp } from "@/components/app-provider"
import { initialOf } from "@/components/profile-menu"
import { formatAgeFull, sexLabel, shortName } from "@/lib/format"

/** Thẻ chào ở đầu trang chủ: cá nhân hóa theo bé đang xem, lấp phần giữa trang bằng một khối màu thân thiện. */
export function ChildHero() {
  const { child, today } = useApp()
  return (
    <section aria-label="Hồ sơ bé đang xem" className="relative overflow-hidden rounded-2xl bg-primary p-5 text-primary-foreground">
      <span aria-hidden="true" className="absolute -top-12 -right-10 size-44 rounded-full bg-white/10" />
      <span aria-hidden="true" className="absolute -right-2 -bottom-16 size-32 rounded-full bg-white/10" />
      <span aria-hidden="true" className="absolute top-6 right-28 size-6 rounded-full bg-white/15" />
      <div className="relative flex items-center gap-4">
        <span
          aria-hidden="true"
          className="grid size-16 shrink-0 place-items-center rounded-full bg-primary-foreground font-heading text-3xl font-bold text-primary"
        >
          {child ? initialOf(child.name) : ""}
        </span>
        <div className="min-w-0">
          <h1 className="font-heading text-2xl leading-tight font-bold">
            {child ? `Xin chào ba mẹ của ${shortName(child.name)}` : "Xin chào ba mẹ"}
          </h1>
          <p className="mt-1 text-base">{child && today ? `${sexLabel(child.sex)} · ${formatAgeFull(child.birth_date, today)}` : "Đang tải…"}</p>
        </div>
      </div>
    </section>
  )
}
