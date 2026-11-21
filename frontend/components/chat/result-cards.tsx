import { Ban, Info, Phone, TriangleAlert } from "lucide-react"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import type { CareCard, ChatResult } from "@/lib/types"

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
