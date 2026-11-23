"use client"

import { MessageCircle, X } from "lucide-react"
import { Dialog as DialogPrimitive } from "radix-ui"

import { ChatPanel } from "@/components/chat/chat-panel"
import { useChat } from "@/components/chat/chat-provider"

/** Bong bóng chat nổi: chạm để mở khung hỏi đáp (cửa sổ dưới cùng trên điện thoại, hộp nhỏ góc phải trên máy tính). */
export function ChatBubble() {
  const { open, setOpen } = useChat()
  return (
    <>
      {!open && (
        <button
          type="button"
          onClick={() => setOpen(true)}
          aria-label="Mở hỏi đáp"
          title="Hỏi đáp"
          className="fixed right-4 bottom-5 z-40 hidden size-14 place-items-center md:grid rounded-full bg-primary text-primary-foreground shadow-lg transition-transform hover:scale-105 focus-visible:ring-4 focus-visible:ring-ring/50 focus-visible:outline-none md:right-6 md:bottom-6"
        >
          <MessageCircle className="size-7" aria-hidden="true" />
        </button>
      )}
      <DialogPrimitive.Root open={open} onOpenChange={setOpen}>
        <DialogPrimitive.Portal>
          <DialogPrimitive.Overlay className="fixed inset-0 z-50 bg-black/40 md:bg-transparent" />
          <DialogPrimitive.Content
            aria-describedby={undefined}
            className="fixed inset-x-0 bottom-0 z-50 flex h-[85dvh] flex-col overflow-hidden rounded-t-2xl border bg-card text-card-foreground shadow-xl outline-none data-[state=closed]:animate-out data-[state=closed]:slide-out-to-bottom data-[state=open]:animate-in data-[state=open]:slide-in-from-bottom md:inset-x-auto md:right-6 md:bottom-6 md:h-[640px] md:w-[420px] md:rounded-2xl"
          >
            <div className="flex items-center justify-between border-b px-4 py-2">
              <DialogPrimitive.Title className="flex items-center gap-2 font-heading text-lg font-semibold">
                <MessageCircle className="size-5 text-primary" aria-hidden="true" />
                Hỏi đáp an toàn
              </DialogPrimitive.Title>
              <DialogPrimitive.Close
                aria-label="Đóng hỏi đáp"
                className="grid size-11 place-items-center rounded-lg text-muted-foreground hover:bg-muted focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
              >
                <X className="size-5" aria-hidden="true" />
              </DialogPrimitive.Close>
            </div>
            <ChatPanel />
          </DialogPrimitive.Content>
        </DialogPrimitive.Portal>
      </DialogPrimitive.Root>
    </>
  )
}
