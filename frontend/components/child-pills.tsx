"use client"

import { useApp } from "@/components/app-provider"
import { formatAgeFull, sexLabel, shortName } from "@/lib/format"

export function ChildPills() {
  const { children, child, setChildId, today } = useApp()
  if (children.length === 0) return <p className="text-muted-foreground">Đang tải danh sách bé…</p>

  return (
    <div className="flex flex-col gap-2">
      <div role="group" aria-label="Chọn bé" className="flex flex-wrap gap-2">
        {children.map((c) => {
          const active = c.id === child?.id
          const name = shortName(c.name)
          return (
            <button
              key={c.id}
              type="button"
              aria-pressed={active}
              onClick={() => setChildId(c.id)}
              className={`flex h-11 items-center gap-2 rounded-full border pr-4 pl-1.5 text-base font-medium transition-colors focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none ${
                active ? "border-primary bg-primary text-primary-foreground" : "bg-card hover:bg-muted"
              }`}
            >
              <span
                aria-hidden="true"
                className={`grid size-8 place-items-center rounded-full text-sm font-bold ${
                  active ? "bg-primary-foreground text-primary" : "bg-secondary text-primary"
                }`}
              >
                {name.replace(/^Bé\s+/, "").charAt(0).toUpperCase()}
              </span>
              {name}
            </button>
          )
        })}
      </div>
      {child && today && (
        <p className="text-muted-foreground" aria-live="polite">
          <span className="font-medium text-foreground">{shortName(child.name)}</span> · {sexLabel(child.sex)} ·{" "}
          {formatAgeFull(child.birth_date, today)}
        </p>
      )}
    </div>
  )
}
