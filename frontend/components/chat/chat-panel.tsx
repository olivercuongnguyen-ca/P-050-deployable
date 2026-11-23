"use client"

import { Send } from "lucide-react"
import { useEffect, useRef, useState } from "react"

import { useApp } from "@/components/app-provider"
import { useChat, type Msg } from "@/components/chat/chat-provider"
import { AnswerCard, BotBubble, ChildStatusCard, ClarifyCard, DosageBlockedCard, EmergencyBanner } from "@/components/chat/result-cards"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { clockTime, shortName } from "@/lib/format"

// Chip có ghi tuổi trong câu: tuổi trong câu luôn được ưu tiên hơn hồ sơ bé đang chọn.
const SUGGESTIONS = [
  "Bé 2 tháng sốt 38,5 độ, bú kém",
  "Bé 14 tháng sốt 39 độ, uống mấy ml Hapacol?",
  "Bé 8 tháng sổ mũi nên làm gì?",
  "Cân nặng của bé có bình thường không?",
  "Bé đã tiêm đủ chưa?",
]

const stamp = (at: number) => clockTime(new Date(at).toISOString())

function Label2({ children }: { children: React.ReactNode }) {
  return <p className="mb-1 px-1 text-xs font-semibold text-primary">{children}</p>
}

function Assistant({ m, onPick, pending }: { m: Msg; onPick: (t: string) => void; pending: boolean }) {
  const r = m.result
  return (
    <div>
      <Label2>PediSafe AI · {stamp(m.at)}</Label2>
      {m.error ? (
        <p role="alert" className="rounded-xl bg-destructive/10 p-4 text-destructive">
          {m.error}
        </p>
      ) : r?.type === "emergency" ? (
        <EmergencyBanner r={r} />
      ) : r?.type === "dosage_blocked" ? (
        <DosageBlockedCard r={r} />
      ) : r?.type === "answer" ? (
        <AnswerCard r={r} />
      ) : r?.type === "clarify" ? (
        <ClarifyCard r={r} onPick={onPick} disabled={pending} />
      ) : r?.type === "child_status" ? (
        <ChildStatusCard r={r} />
      ) : null}
    </div>
  )
}

export function ChatPanel() {
  const { msgs, pending, ask } = useChat()
  const { child } = useApp()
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
      <div className="flex-1 overflow-y-auto bg-background px-4 py-3">
        <div role="log" aria-live="polite" aria-label="Cuộc trò chuyện" className="flex flex-col gap-4">
          <div>
            <Label2>PediSafe AI</Label2>
            <BotBubble>
              Xin chào ba mẹ{child ? ` của ${shortName(child.name)}` : ""}! Mình là trợ lý PediSafe. Hôm nay bé có gì khiến bạn băn khoăn, hoặc mình có thể giúp gì cho bạn?
            </BotBubble>
          </div>
          {msgs.map((m) =>
            m.role === "user" ? (
              <div key={m.id} className="ml-auto max-w-[85%] rounded-2xl rounded-br-sm border border-primary/30 bg-secondary px-3 py-2.5">
                <p className="text-xs font-semibold text-primary">Phụ huynh · {stamp(m.at)}</p>
                <p>{m.text}</p>
              </div>
            ) : (
              <Assistant key={m.id} m={m} onPick={submit} pending={pending} />
            ),
          )}
          {pending && <p className="text-muted-foreground">Đang trả lời…</p>}
          <div ref={endRef} />
        </div>
      </div>

      <div className="flex flex-col gap-2 border-t bg-card px-3 pt-2 pb-3">
        <div role="group" aria-label="Câu hỏi gợi ý" className="flex gap-2 overflow-x-auto pb-1">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              type="button"
              disabled={pending}
              onClick={() => submit(s)}
              className="min-h-11 shrink-0 rounded-full border border-info/30 bg-info-soft px-4 text-sm font-medium whitespace-nowrap text-info focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none disabled:opacity-50"
            >
              {s}
            </button>
          ))}
        </div>
        <form
          onSubmit={(e) => {
            e.preventDefault()
            submit(text)
          }}
          className="flex items-center gap-2"
        >
          <Label htmlFor="chat-input" className="sr-only">
            Câu hỏi của bạn
          </Label>
          <Input
            id="chat-input"
            value={text}
            onChange={(e) => setText(e.target.value)}
            maxLength={2000}
            autoComplete="off"
            placeholder="Nhập câu hỏi về bé…"
            className="h-12 rounded-full px-4"
          />
          <button
            type="submit"
            aria-label="Gửi"
            disabled={pending || !text.trim()}
            className="grid size-12 shrink-0 place-items-center rounded-full bg-primary text-primary-foreground disabled:opacity-50 focus-visible:ring-4 focus-visible:ring-ring/50 focus-visible:outline-none"
          >
            <Send className="size-5" aria-hidden="true" />
          </button>
        </form>
      </div>
    </>
  )
}
