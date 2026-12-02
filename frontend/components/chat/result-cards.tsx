import { Ban, CircleCheck, Clock, Info, Phone, TriangleAlert } from "lucide-react"
import Link from "next/link"

import { DoctorLive } from "@/components/chat/doctor-live"
import { useChat } from "@/components/chat/chat-provider"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import type { CareCard, ChatResult, StatusSection } from "@/lib/types"

export function EmergencyBanner({ r }: { r: Extract<ChatResult, { type: "emergency" }> }) {
  return (
    <section role="alert" className="flex flex-col gap-4 rounded-2xl bg-destructive p-5 text-white">
      <h2 className="flex items-center gap-2 font-heading text-xl font-bold">
        <TriangleAlert className="size-6 shrink-0" aria-hidden="true" />
        Dấu hiệu nguy hiểm — hãy gọi {r.call} ngay
      </h2>
      <p className="text-lg">{r.message}</p>
      {r.reasons.length > 0 && (
        <ul className="list-disc pl-5">
          {r.reasons.map((x) => (
            <li key={x.code}>{x.reason}</li>
          ))}
        </ul>
      )}
      {r.case_id && r.child_id && r.doctor_name && <DoctorLive childId={r.child_id} caseId={r.case_id} doctorName={r.doctor_name} />}
      <a
        href={`tel:${r.call}`}
        className="inline-flex h-14 items-center justify-center gap-2 rounded-xl bg-white px-6 text-lg font-bold text-destructive focus-visible:ring-4 focus-visible:ring-white/60 focus-visible:outline-none"
      >
        <Phone className="size-5" aria-hidden="true" />
        Gọi {r.call}
      </a>
    </section>
  )
}

function CardBlock({ card }: { card: CareCard }) {
  const hasContent = card.steps.length > 0 || card.when_to_see_doctor.length > 0
  return (
    <div className="flex flex-col gap-2 rounded-xl border bg-card p-4">
      <h3 className="font-heading font-semibold">{card.title}</h3>
      {!hasContent ? (
        <p className="text-muted-foreground">Chưa có nội dung đã được xác nhận cho chủ đề này.</p>
      ) : (
        <>
          {card.steps.length > 0 && (
            <div>
              <p className="font-medium">Chăm sóc tại nhà</p>
              <ul className="list-disc pl-5">
                {card.steps.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ul>
            </div>
          )}
          {card.when_to_see_doctor.length > 0 && (
            <div>
              <p className="font-medium text-destructive">Khi nào cần đi khám</p>
              <ul className="list-disc pl-5">
                {card.when_to_see_doctor.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ul>
            </div>
          )}
          {card.source && <p className="text-sm text-muted-foreground">Nguồn: {card.source}</p>}
        </>
      )}
    </div>
  )
}

/** Cảnh báo chống chỉ định theo tuổi (tất định, từ data/contraindications.yaml) — hiện TRƯỚC nội dung khác. */
function Warnings({ items }: { items: string[] | undefined }) {
  if (!items?.length) return null
  return (
    <div role="alert" className="flex flex-col gap-1 rounded-xl border-2 border-destructive/60 bg-destructive/10 p-3 text-destructive">
      {items.map((w) => (
        <p key={w} className="flex items-start gap-2 font-medium">
          <TriangleAlert className="mt-0.5 size-5 shrink-0" aria-hidden="true" />
          {w}
        </p>
      ))}
    </div>
  )
}

/** Cờ VÀNG "Cần chú ý" (tất định, từ data/symptom_flags.yaml): bé chưa cần gọi 115 nhưng nên theo dõi / đi khám.
 *  Có icon + chữ, không chỉ dựa vào màu. Màu đỏ chỉ dành cho cấp cứu. */
function WarningBanner({ level, flags }: { level: "none" | "warning" | undefined; flags: { code: string; reason: string; advice: string }[] | undefined }) {
  if (level !== "warning" || !flags?.length) return null
  return (
    <section role="status" aria-label="Cần chú ý" className="flex flex-col gap-2 rounded-xl border-2 border-warning bg-warning-soft p-3 text-warning">
      <h3 className="flex items-center gap-2 font-heading text-base font-semibold">
        <TriangleAlert className="size-5 shrink-0" aria-hidden="true" />
        Cần chú ý
      </h3>
      <ul className="flex flex-col gap-1">
        {flags.map((f) => (
          <li key={f.code}>
            <span className="font-medium">{f.reason}</span>
            {f.advice && <span> — {f.advice}</span>}
          </li>
        ))}
      </ul>
    </section>
  )
}

export function DosageBlockedCard({ r }: { r: Extract<ChatResult, { type: "dosage_blocked" }> }) {
  return (
    <Card className="border-2 border-warning">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-lg">
          <Ban className="size-5 text-warning" aria-hidden="true" />
          Không đưa liều thuốc
        </CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        <Warnings items={r.warnings} />
        <WarningBanner level={r.alert_level} flags={r.flags} />
        <p>{r.message}</p>
        {r.care_cards.map((c) => (
          <CardBlock key={c.id} card={c} />
        ))}
        {r.sources.length > 0 && <p className="text-sm text-muted-foreground">Nguồn: {r.sources.join("; ")}</p>}
      </CardContent>
    </Card>
  )
}

export function AnswerCard({ r }: { r: Extract<ChatResult, { type: "answer" }> }) {
  return (
    <Card>
      <CardContent className="flex flex-col gap-3">
        <Warnings items={r.warnings} />
        <WarningBanner level={r.alert_level} flags={r.flags} />
        <p className="whitespace-pre-line">{r.message}</p>
        {r.needs_age && (
          <p className="flex items-start gap-2 rounded-lg bg-secondary p-3">
            <Info className="mt-0.5 size-5 shrink-0 text-primary" aria-hidden="true" />
            Cho mình biết bé bao nhiêu tháng tuổi (ví dụ “bé 5 tháng”) để đánh giá chính xác hơn, nhất là với bé dưới 3 tháng.
          </p>
        )}
        {r.sources.length > 0 && <p className="text-sm text-muted-foreground">Nguồn: {r.sources.join("; ")}</p>}
        <p className="border-t pt-3 text-sm text-muted-foreground">{r.disclaimer}</p>
      </CardContent>
    </Card>
  )
}

/** Bong bóng của trợ lý (bên trái). */
export function BotBubble({ children }: { children: React.ReactNode }) {
  return <div className="mr-auto max-w-[92%] rounded-2xl rounded-bl-sm bg-muted px-4 py-3 text-foreground">{children}</div>
}

export function ClarifyCard({ r, onPick, disabled }: { r: Extract<ChatResult, { type: "clarify" }>; onPick: (text: string) => void; disabled: boolean }) {
  return (
    <div className="flex flex-col gap-2">
      <BotBubble>{r.message}</BotBubble>
      {r.options.length > 0 && (
        <div className="flex flex-wrap gap-2" role="group" aria-label="Chọn nhanh">
          {r.options.map((o) => (
            <Button key={o.text} variant="outline" disabled={disabled} onClick={() => onPick(o.text)} className="h-auto min-h-11 max-w-full py-2 text-left whitespace-normal">
              {o.label}
            </Button>
          ))}
        </div>
      )}
    </div>
  )
}

const TONE = {
  ok: { head: "bg-success-soft text-success", Icon: CircleCheck },
  info: { head: "bg-muted text-foreground", Icon: Info },
  watch: { head: "bg-warning-soft text-warning", Icon: Clock },
  alert: { head: "bg-destructive text-white", Icon: TriangleAlert },
} as const

function StatusBlock({ section }: { section: StatusSection }) {
  const { setOpen } = useChat()
  const { head, Icon } = TONE[section.tone]
  return (
    <div className="flex flex-col gap-2">
      <div className={`flex flex-col gap-0.5 rounded-xl p-3 ${head}`}>
        <p className="text-sm font-medium">{section.heading}</p>
        <p className="flex items-center gap-2 font-heading text-lg font-semibold">
          <Icon className="size-5 shrink-0" aria-hidden="true" />
          {section.headline ?? section.heading}
        </p>
      </div>
      {section.lines.map((l) => (
        <p key={l}>{l}</p>
      ))}
      {section.link && (
        <Button asChild variant="outline" className="w-fit">
          <Link href={section.link.href} onClick={() => setOpen(false)}>
            {section.link.label} →
          </Link>
        </Button>
      )}
    </div>
  )
}

export function ChildStatusCard({ r }: { r: Extract<ChatResult, { type: "child_status" }> }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">{r.title}</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        {r.sections.map((s) => (
          <StatusBlock key={s.heading} section={s} />
        ))}
        <p className="border-t pt-3 text-sm text-muted-foreground">{r.disclaimer}</p>
      </CardContent>
    </Card>
  )
}
