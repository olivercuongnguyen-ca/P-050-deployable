"use client"

import { Check, Clock, Eye, Scale, Send, Syringe, TriangleAlert } from "lucide-react"
import { useState } from "react"

import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { markCaseSeen, replyToCase } from "@/lib/api"
import { clockTime, formatAgeFull, formatKg, sexLabel, shortName, timeAgo } from "@/lib/format"
import type { CaseItem } from "@/lib/types"

const TEMPLATES = [
  "Bác đã nhận thông tin. Hãy đưa bé đến cơ sở y tế gần nhất ngay, hoặc gọi 115 nếu bé nặng hơn.",
  "Bác đã xem. Hãy theo dõi bé trong 24 giờ tới và nhắn lại nếu bé có thêm dấu hiệu bất thường.",
  "Hãy cân lại bé trong 1 tuần và đặt lịch khám để bác kiểm tra tăng trưởng.",
]

const STATUS = {
  new: { label: "Mới", cls: "bg-primary text-primary-foreground", Icon: Clock },
  seen: { label: "Đã xem", cls: "bg-muted text-foreground", Icon: Eye },
  replied: { label: "Đã trả lời", cls: "bg-success-soft text-success", Icon: Check },
} as const

export function CaseCard({ item, now, fresh, onChanged }: { item: CaseItem; now: number; fresh: boolean; onChanged: (replied: boolean) => void }) {
  const emergency = item.severity === "emergency"
  const st = STATUS[item.status]
  const [composing, setComposing] = useState(false)
  const [text, setText] = useState("")
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const name = shortName(item.child.name)

  async function run(action: () => Promise<unknown>, replied = false) {
    setBusy(true)
    setError(null)
    try {
      await action()
      onChanged(replied)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <article
      aria-label={`${emergency ? "Ca khẩn cấp" : "Ca cảnh báo"} của ${name}`}
      data-testid="case-card"
      data-severity={item.severity}
      data-status={item.status}
      className={`flex flex-col gap-3 rounded-2xl border-2 bg-card p-4 transition-shadow ${
        emergency ? "border-destructive/60" : "border-warning/40"
      } ${fresh ? "ring-4 ring-primary/40" : ""}`}
    >
      <div className="flex flex-wrap items-center gap-2">
        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-semibold ${
            emergency ? "bg-destructive text-white" : "bg-warning-soft text-warning"
          }`}
        >
          <TriangleAlert className="size-4" aria-hidden="true" />
          {emergency ? "Khẩn cấp" : "Cảnh báo"}
        </span>
        <span className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-medium ${st.cls}`}>
          <st.Icon className="size-4" aria-hidden="true" />
          {st.label}
        </span>
        {fresh && <span className="text-sm font-semibold text-primary">Ca mới vừa đến</span>}
        <span className="ml-auto text-sm text-muted-foreground">
          {timeAgo(item.created_at, now)} · {clockTime(item.created_at)}
        </span>
      </div>

      <div className="flex items-center gap-3">
        <span aria-hidden="true" className="grid size-11 shrink-0 place-items-center rounded-full bg-secondary font-bold text-primary">
          {shortName(item.child.name).replace(/^Bé\s+/, "").charAt(0).toUpperCase()}
        </span>
        <div>
          <p className="font-heading text-lg leading-tight font-semibold">{name}</p>
          <p className="text-muted-foreground">
            {sexLabel(item.child.sex)} · {formatAgeFull(item.child.birth_date, item.on_date)}
          </p>
        </div>
      </div>

      <div className="flex flex-col gap-2">
        <p className="font-semibold">{item.title}</p>
        {item.parent_message && (
          <blockquote className="rounded-lg border-l-4 border-border bg-muted px-3 py-2 italic">“{item.parent_message}”</blockquote>
        )}
        <ul className="list-disc pl-5">
          {item.reasons.map((r) => (
            <li key={r}>{r}</li>
          ))}
        </ul>
        <p className="flex flex-wrap gap-x-5 gap-y-1 text-sm text-muted-foreground">
          {item.latest_weight_kg !== null && (
            <span className="flex items-center gap-1.5">
              <Scale className="size-4" aria-hidden="true" />
              Cân nặng mới nhất {formatKg(item.latest_weight_kg)} kg
            </span>
          )}
          <span className="flex items-center gap-1.5">
            <Syringe className="size-4" aria-hidden="true" />
            {item.overdue_vaccines > 0 ? `${item.overdue_vaccines} mũi tiêm quá hạn` : "Không có mũi quá hạn"}
          </span>
        </p>
      </div>

      {item.status === "replied" && item.doctor_reply && (
        <div className="rounded-xl bg-success-soft p-3 text-success">
          <p className="text-sm font-semibold">Đã nhắn cho phụ huynh lúc {item.replied_at ? clockTime(item.replied_at) : ""}</p>
          <p>{item.doctor_reply}</p>
        </div>
      )}

      {error && (
        <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
          {error}
        </p>
      )}

      {item.status !== "replied" && (
        <div className="flex flex-col gap-3">
          <div className="flex flex-wrap gap-2">
            {item.status === "new" && (
              <Button variant="outline" disabled={busy} onClick={() => run(() => markCaseSeen(item.id))}>
                <Eye aria-hidden="true" />
                Đánh dấu đã xem
              </Button>
            )}
            {item.status !== "new" && !composing && (
              <Button onClick={() => setComposing(true)}>
                <Send aria-hidden="true" />
                Nhắn cho phụ huynh
              </Button>
            )}
          </div>
          {item.status === "new" && (
            <p className="text-sm text-muted-foreground">Hãy xem kỹ ca rồi bấm “Đánh dấu đã xem” để nhắn cho phụ huynh.</p>
          )}
          {item.status !== "new" && composing && (
            <form
              onSubmit={(e) => {
                e.preventDefault()
                if (text.trim()) void run(() => replyToCase(item.id, text), true)
              }}
              className="flex flex-col gap-2 rounded-xl border p-3"
            >
              <Label htmlFor={`reply-${item.id}`}>Lời nhắn cho phụ huynh</Label>
              <div className="flex flex-wrap gap-2" role="group" aria-label="Mẫu trả lời nhanh">
                {TEMPLATES.map((t) => (
                  <Button key={t} type="button" variant="secondary" className="h-auto min-h-11 max-w-full py-2 text-left whitespace-normal" onClick={() => setText(t)}>
                    {t.length > 48 ? `${t.slice(0, 48)}…` : t}
                  </Button>
                ))}
              </div>
              <textarea
                id={`reply-${item.id}`}
                value={text}
                onChange={(e) => setText(e.target.value)}
                rows={3}
                maxLength={1000}
                placeholder="Nhập lời nhắn…"
                className="w-full rounded-lg border border-input bg-background p-3 text-base focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
              />
              <div className="flex gap-2">
                <Button type="submit" disabled={busy || !text.trim()}>
                  {busy ? "Đang gửi…" : "Gửi cho phụ huynh"}
                </Button>
                <Button type="button" variant="ghost" onClick={() => setComposing(false)}>
                  Đóng
                </Button>
              </div>
            </form>
          )}
        </div>
      )}
    </article>
  )
}
