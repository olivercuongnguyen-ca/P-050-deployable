"use client"

import { Bell } from "lucide-react"

import { useApp } from "@/components/app-provider"
import { StatusBadge } from "@/components/status-badge"
import { Button } from "@/components/ui/button"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { formatDate, shortName } from "@/lib/format"

export function NotificationBell({ onTeal = false }: { onTeal?: boolean }) {
  const { notifications, child } = useApp()
  const name = child ? shortName(child.name) : "bé"
  const count = notifications?.count ?? 0
  const label =
    count === 0
      ? `${name} chưa có thông báo tiêm chủng`
      : `${count} thông báo tiêm chủng cho ${name}: ${notifications?.overdue ?? 0} quá hạn, ${notifications?.due_soon ?? 0} sắp đến hạn`

  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button variant="outline" size="icon" aria-label={label} className={`relative ${onTeal ? "max-md:border-white/30 max-md:bg-white/15 max-md:text-white max-md:hover:bg-white/25 max-md:hover:text-white" : ""}`}>
          <Bell aria-hidden="true" />
          {count > 0 && (
            <span
              aria-hidden="true"
              className="absolute -top-1.5 -right-1.5 grid min-w-5 place-items-center rounded-full border-2 border-card bg-warning-strong px-1 text-xs font-bold text-warning-strong-foreground tabular-nums max-md:border-[#0f766e]"
            >
              {count}
            </span>
          )}
        </Button>
      </PopoverTrigger>
      <PopoverContent align="end" className="w-[min(22rem,calc(100vw-2rem))] gap-3">
        <p className="font-heading font-semibold">Nhắc lịch tiêm của {name}</p>
        {count === 0 ? (
          <p className="text-muted-foreground">{name} chưa có mũi nào sắp đến hạn hoặc quá hạn.</p>
        ) : (
          <ul className="flex max-h-80 flex-col gap-3 overflow-y-auto">
            {notifications?.items.map((n) => (
              <li key={`${n.child_id}-${n.vaccine}-${n.dose}`} className="flex flex-col gap-1.5 border-b pb-3 last:border-0 last:pb-0">
                <span className="font-medium">
                  {n.disease_short} · mũi {n.dose}
                </span>
                <span className="text-muted-foreground">Dự kiến {formatDate(n.due_date)}</span>
                <span>
                  <StatusBadge status={n.status} daysUntil={n.days_until} />
                </span>
              </li>
            ))}
          </ul>
        )}
      </PopoverContent>
    </Popover>
  )
}
