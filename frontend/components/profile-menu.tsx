"use client"

import { Check, Plus } from "lucide-react"
import Link from "next/link"
import { useState } from "react"

import { useApp } from "@/components/app-provider"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { formatAgeFull, sexLabel, shortName } from "@/lib/format"

export const initialOf = (name: string) => shortName(name).replace(/^Bé\s+/, "").charAt(0).toUpperCase()

/** Ảnh đại diện góc phải: chạm để mở danh sách hồ sơ bé và đổi bé. */
export function ProfileMenu({ onTeal = false }: { onTeal?: boolean }) {
  const { children, child, setChildId, today } = useApp()
  const [open, setOpen] = useState(false)

  if (!child) return <span className="size-11 rounded-full bg-muted" aria-hidden="true" />
  const name = shortName(child.name)

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <button
          type="button"
          aria-label={`Hồ sơ bé: ${name}. Chạm để đổi bé`}
          className={`grid size-11 shrink-0 place-items-center rounded-full bg-primary text-lg font-bold text-primary-foreground ring-2 ring-card focus-visible:ring-4 focus-visible:ring-ring/50 focus-visible:outline-none ${onTeal ? "max-md:bg-white max-md:text-primary max-md:ring-white/40" : ""}`}
        >
          {initialOf(child.name)}
        </button>
      </PopoverTrigger>
      <PopoverContent align="end" className="w-[min(21rem,calc(100vw-2rem))] gap-3">
        <p className="font-heading text-lg font-semibold">Chọn hồ sơ bé</p>
        <div role="radiogroup" aria-label="Chọn bé" className="flex flex-col gap-2">
          {children.map((c) => {
            const active = c.id === child.id
            return (
              <button
                key={c.id}
                type="button"
                role="radio"
                aria-checked={active}
                onClick={() => {
                  setChildId(c.id)
                  setOpen(false)
                }}
                className={`flex min-h-16 items-center gap-3 rounded-xl border p-2.5 text-left transition-colors focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none ${
                  active ? "border-primary bg-secondary" : "hover:bg-muted"
                }`}
              >
                <span
                  aria-hidden="true"
                  className={`grid size-11 shrink-0 place-items-center rounded-full text-lg font-bold ${
                    active ? "bg-primary text-primary-foreground" : "bg-muted text-primary"
                  }`}
                >
                  {initialOf(c.name)}
                </span>
                <span className="flex min-w-0 flex-1 flex-col">
                  <span className="font-semibold">{shortName(c.name)}</span>
                  <span className="text-sm text-muted-foreground">
                    {sexLabel(c.sex)} · {formatAgeFull(c.birth_date, today)}
                  </span>
                </span>
                {active && <Check className="size-5 shrink-0 text-primary" aria-hidden="true" />}
              </button>
            )
          })}
        </div>
        <Link
          href="/profile/new"
          onClick={() => setOpen(false)}
          className="flex min-h-12 items-center justify-center gap-2 rounded-xl border border-dashed font-semibold text-primary hover:bg-muted focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
        >
          <Plus className="size-5" aria-hidden="true" />
          Thêm bé
        </Link>
      </PopoverContent>
    </Popover>
  )
}
