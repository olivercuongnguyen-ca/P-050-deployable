"use client"

import { CalendarDays } from "lucide-react"

import { useApp } from "@/components/app-provider"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { formatDayMonth, toLocalISO } from "@/lib/format"
import { useRealToday } from "@/lib/use-persisted"

/** Chế độ demo: đổi "hôm nay" để trình diễn nhắc lịch tiêm. Gọn trong một chip để không làm phụ huynh bối rối. */
export function DemoChip({ onTeal = false }: { onTeal?: boolean }) {
  const { today, setToday } = useApp()
  const realToday = useRealToday(toLocalISO)
  const shifted = Boolean(today) && Boolean(realToday) && today !== realToday

  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button
          variant={shifted ? "default" : "outline"}
          aria-label={shifted ? `Chế độ demo, đang giả lập ngày ${formatDayMonth(today)}` : "Chế độ demo"}
          className={`px-3 ${onTeal ? "max-md:border-white/30 max-md:bg-white/15 max-md:text-white max-md:hover:bg-white/25 max-md:hover:text-white" : ""}`}
        >
          <CalendarDays aria-hidden="true" />
          <span className="hidden sm:inline">{shifted ? `Demo: ${formatDayMonth(today)}` : "Chế độ demo"}</span>
        </Button>
      </PopoverTrigger>
      <PopoverContent align="end" className="w-[min(20rem,calc(100vw-2rem))] gap-3">
        <p className="font-heading font-semibold">Chế độ demo</p>
        <p className="text-muted-foreground">Đổi ngày “hôm nay” để xem nhắc lịch tiêm thay đổi thế nào.</p>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="demo-date">Ngày demo</Label>
          <Input id="demo-date" type="date" value={today} onChange={(e) => setToday(e.target.value)} />
        </div>
        <Button variant="outline" onClick={() => setToday(realToday)} disabled={!shifted}>
          Về hôm nay
        </Button>
      </PopoverContent>
    </Popover>
  )
}
