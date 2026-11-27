"use client"

import { useState } from "react"

import { useApp } from "@/components/app-provider"
import { StatusBadge } from "@/components/status-badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from "@/components/ui/sheet"
import { markVaccinated, unmarkVaccinated } from "@/lib/api"
import { formatDate } from "@/lib/format"
import type { VaccineStatus } from "@/lib/types"

type Props = { item: VaccineStatus | null; onClose: () => void; onChanged: () => void }

export function VaccineSheet({ item, onClose, onChanged }: Props) {
  return (
    <Sheet open={item !== null} onOpenChange={(o) => !o && onClose()}>
      <SheetContent aria-describedby={undefined}>
        {item && <Body key={`${item.vaccine_id}-${item.dose}`} item={item} onClose={onClose} onChanged={onChanged} />}
      </SheetContent>
    </Sheet>
  )
}

function Body({ item, onClose, onChanged }: { item: VaccineStatus; onClose: () => void; onChanged: () => void }) {
  const { child, today } = useApp()
  const [givenOn, setGivenOn] = useState(today)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const done = item.status === "done"

  async function run(action: () => Promise<unknown>) {
    if (!child) return
    setBusy(true)
    setError(null)
    try {
      await action()
      onChanged()
      onClose()
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <SheetHeader>
        <SheetTitle>
          {item.disease_short} — mũi {item.dose}
        </SheetTitle>
        <SheetDescription>{item.vaccine}</SheetDescription>
      </SheetHeader>
      <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-2">
        <dt className="text-muted-foreground">Phòng bệnh</dt>
        <dd className="font-medium">{item.protects_against || item.disease_short}</dd>
        <dt className="text-muted-foreground">Chương trình</dt>
        <dd className="font-medium">{item.program === "tcmr" ? "Miễn phí (tiêm chủng mở rộng)" : "Dịch vụ (tự chọn, có phí)"}</dd>
        <dt className="text-muted-foreground">Dự kiến tiêm</dt>
        <dd className="font-medium tabular-nums">{item.due_date ? formatDate(item.due_date) : "Khi cần"}</dd>
        <dt className="text-muted-foreground">Trạng thái</dt>
        <dd>
          <StatusBadge status={item.status} daysUntil={item.days_until} />
        </dd>
        {done && item.given_on && (
          <>
            <dt className="text-muted-foreground">Đã tiêm ngày</dt>
            <dd className="font-medium tabular-nums">{formatDate(item.given_on)}</dd>
          </>
        )}
      </dl>
      {item.note && <p className="rounded-lg bg-muted p-3 text-sm">{item.note}</p>}
      {error && (
        <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
          {error}
        </p>
      )}
      {done ? (
        <Button variant="outline" disabled={busy} onClick={() => child && run(() => unmarkVaccinated(child.id, item.vaccine_id, item.dose))}>
          {busy ? "Đang lưu…" : "Bỏ đánh dấu (bấm nhầm)"}
        </Button>
      ) : (
        <div className="flex flex-col gap-3">
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="given-on">Ngày bé được tiêm</Label>
            <Input id="given-on" type="date" value={givenOn} onChange={(e) => setGivenOn(e.target.value)} />
          </div>
          <Button size="lg" disabled={busy || !givenOn} onClick={() => child && run(() => markVaccinated(child.id, item.vaccine_id, item.dose, givenOn, today))}>
            {busy ? "Đang lưu…" : "Bé đã tiêm mũi này rồi"}
          </Button>
          <p className="text-sm text-muted-foreground">PediSafe sẽ ghi lại và nhắc đúng lịch cho các mũi sau.</p>
        </div>
      )}
    </>
  )
}
