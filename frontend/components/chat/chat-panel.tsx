"use client"

import { Send } from "lucide-react"
import { useEffect, useRef, useState } from "react"

import { AnswerCard, DosageBlockedCard, EmergencyBanner } from "@/components/chat/result-cards"
import { useChat } from "@/components/chat/chat-provider"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"

// Chip có ghi tuổi trong câu: tuổi trong câu luôn được ưu tiên hơn hồ sơ bé đang chọn.
const SUGGESTIONS = [
  "Bé 2 tháng sốt 38,5 độ, bú kém",
  "Bé 14 tháng sốt 39 độ, uống mấy ml Hapacol?",
  "Bé 8 tháng sổ mũi nên làm gì?",
]

export function ChatPanel() {
  const { msgs, pending, ask } = useChat()
  const [text, setText] = useState("")
  const endRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "nearest", behavior: "smooth" })
  }, [msgs, pending])

  function submit(q: string) {
    if (!q.trim() || pending) return
    setText("")
    void ask(q)
  }

  return (
    <>
      <div className="flex-1 overflow-y-auto px-4 py-3">
        <p className="mb-4 text-muted-foreground">
          Bạn có thể hỏi cách chăm sóc bé tại nhà khi bé bị sốt, ho, sổ mũi, tiêu chảy hoặc nôn, và khi nào cần đưa bé đi khám.
        </p>
        <div role="log" aria-live="polite" aria-label="Cuộc trò chuyện" className="flex flex-col gap-4">
          {msgs.map((m) =>
            m.role === "user" ? (
              <div key={m.id} className="ml-auto max-w-[85%] rounded-2xl rounded-br-sm bg-primary px-4 py-3 text-primary-foreground">
                {m.text}
              </div>
            ) : m.error ? (
              <p key={m.id} role="alert" className="rounded-xl bg-destructive/10 p-4 text-destructive">
                {m.error}
              </p>
            ) : m.result?.type === "emergency" ? (
              <EmergencyBanner key={m.id} r={m.result} />
            ) : m.result?.type === "dosage_blocked" ? (
              <DosageBlockedCard key={m.id} r={m.result} />
            ) : m.result?.type === "answer" ? (
              <AnswerCard key={m.id} r={m.result} />
            ) : null,
          )}
          {pending && <p className="text-muted-foreground">Đang trả lời…</p>}
          <div ref={endRef} />
        </div>

        <section aria-label="Câu hỏi gợi ý" className="mt-4 flex flex-col gap-2">
          <p className="font-medium">Thử hỏi:</p>
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS.map((s) => (
              <Button key={s} variant="outline" disabled={pending} onClick={() => submit(s)} className="h-auto min-h-11 max-w-full py-2 text-left whitespace-normal">
                {s}
              </Button>
            ))}
          </div>
        </section>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault()
          submit(text)
        }}
        className="flex flex-col gap-1.5 border-t bg-card p-3"
      >
        <Label htmlFor="chat-input">Câu hỏi của bạn</Label>
        <div className="flex gap-2">
          <Input
            id="chat-input"
            value={text}
            onChange={(e) => setText(e.target.value)}
            maxLength={2000}
            autoComplete="off"
            placeholder="Ví dụ: Bé 8 tháng sổ mũi nên làm gì?"
          />
          <Button type="submit" disabled={pending || !text.trim()}>
            <Send aria-hidden="true" />
            Gửi
          </Button>
        </div>
      </form>
    </>
  )
}
