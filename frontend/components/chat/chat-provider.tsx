"use client"

import { createContext, useCallback, useContext, useMemo, useRef, useState } from "react"

import { useApp } from "@/components/app-provider"
import { sendChat } from "@/lib/api"
import type { ChatResult } from "@/lib/types"

export type Msg = { id: number; role: "user" | "assistant"; text?: string; result?: ChatResult; error?: string }

type Ctx = {
  open: boolean
  setOpen: (v: boolean) => void
  msgs: Msg[]
  pending: boolean
  ask: (question: string) => Promise<void>
}

const ChatContext = createContext<Ctx | null>(null)

/** Giữ cuộc trò chuyện ở ngoài khung chat để đóng/mở bong bóng không làm mất tin nhắn. */
export function ChatProvider({ children }: { children: React.ReactNode }) {
  const { child, today } = useApp()
  const [open, setOpen] = useState(false)
  const [msgs, setMsgs] = useState<Msg[]>([])
  const [pending, setPending] = useState(false)
  const nextId = useRef(1)

  const ask = useCallback(
    async (question: string) => {
      const q = question.trim()
      if (!q || pending) return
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
    },
    [pending, child?.id, today],
  )

  const value = useMemo(() => ({ open, setOpen, msgs, pending, ask }), [open, msgs, pending, ask])
  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>
}

export function useChat(): Ctx {
  const ctx = useContext(ChatContext)
  if (!ctx) throw new Error("useChat phải nằm trong <ChatProvider>")
  return ctx
}
