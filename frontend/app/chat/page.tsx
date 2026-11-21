"use client"

import { Send } from "lucide-react"
import { useEffect, useRef, useState } from "react"

import { useApp } from "@/components/app-provider"
import { AnswerCard, DosageBlockedCard, EmergencyBanner } from "@/components/chat/result-cards"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { sendChat } from "@/lib/api"
import type { ChatResult } from "@/lib/types"

type Msg = { id: number; role: "user" | "assistant"; text?: string; result?: ChatResult; error?: string }

// Chip có ghi tuổi trong câu: tuổi trong câu luôn được ưu tiên hơn hồ sơ bé đang chọn.
const SUGGESTIONS = [
  "Bé 2 tháng sốt 38,5 độ, bú kém",
  "Bé 14 tháng sốt 39 độ, uống mấy ml Hapacol?",
  "Bé 8 tháng sổ mũi nên làm gì?",
]

export default function ChatPage() {
  const { child, today } = useApp()
  const [msgs, setMsgs] = useState<Msg[]>([])
  const [text, setText] = useState("")
  const [pending, setPending] = useState(false)
  const endRef = useRef<HTMLDivElement>(null)
  const nextId = useRef(1)

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "nearest", behavior: "smooth" })
  }, [msgs, pending])

  async function ask(question: string) {
    const q = question.trim()
    if (!q || pending) return
    setText("")
    setMsgs((m) => [...m, { id: nextId.current++, role: "user", text: q }])
    setPending(true)
    try {
      const result = await sendChat(q, child?.id ?? null, today)
      setMsgs((m) => [...m, { id: nextId.current++, role: "assistant", result }])
    } catch (e) {
      setMsgs((m) => [...m, { id: nextId.current++, role: "assistant", error: (e as Error).message }])
    } finally {
      setPending(false)
    }
  }

  return (
    <div className="mx-auto flex max-w-2xl flex-col gap-4">
      <h1 className="font-heading text-2xl font-bold">Hỏi đáp an toàn</h1>
      <p className="text-muted-foreground">
        Hỏi về sốt, ho, sổ mũi, tiêu chảy, nôn. Mình không đưa liều thuốc; khi có dấu hiệu nguy hiểm mình sẽ báo gọi 115.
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
        <div ref={endRef} className="scroll-mb-24" />
      </div>

      <section aria-label="Câu hỏi gợi ý" className="flex flex-col gap-2">
        <p className="font-medium">Thử hỏi:</p>
        <div className="flex flex-wrap gap-2">
          {SUGGESTIONS.map((s) => (
            <Button key={s} variant="outline" disabled={pending} onClick={() => ask(s)} className="h-auto min-h-11 max-w-full py-2 text-left whitespace-normal">
              {s}
            </Button>
          ))}
        </div>
      </section>

      <form
        onSubmit={(e) => {
          e.preventDefault()
          ask(text)
        }}
        className="flex flex-col gap-1.5 rounded-xl border bg-card p-3"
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
    </div>
  )
}
