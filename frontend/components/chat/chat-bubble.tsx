"use client"

import { ChevronLeft, MessageCircle, Phone, X } from "lucide-react"
import { Dialog as DialogPrimitive } from "radix-ui"

import { useApp } from "@/components/app-provider"
import { ChatPanel } from "@/components/chat/chat-panel"
import { useChat } from "@/components/chat/chat-provider"
import { formatAgeFull, shortName } from "@/lib/format"

/** Chat: điện thoại = màn hình đầy đủ (như mock M4); máy tính = hộp nhỏ ở góc phải, mở bằng bong bóng nổi. */
export function ChatBubble() {
  const { open, setOpen } = useChat()
  const { child, today } = useApp()
  return (
    <>
      {!open && (
        <button
          type="button"
          onClick={() => setOpen(true)}
          aria-label="Mở hỏi đáp"
          title="Hỏi đáp"
          className="fixed right-4 bottom-5 z-40 hidden size-14 place-items-center rounded-full bg-primary text-primary-foreground shadow-lg transition-transform hover:scale-105 focus-visible:ring-4 focus-visible:ring-ring/50 focus-visible:outline-none md:right-6 md:bottom-6 md:grid"
        >
          <MessageCircle className="size-7" aria-hidden="true" />
        </button>
      )}
      <DialogPrimitive.Root open={open} onOpenChange={setOpen}>
        <DialogPrimitive.Portal>
          <DialogPrimitive.Overlay className="fixed inset-0 z-50 bg-black/40 max-md:hidden md:bg-transparent" />
          <DialogPrimitive.Content
            aria-describedby={undefined}
            className="fixed inset-0 z-50 flex h-dvh flex-col overflow-hidden bg-card text-card-foreground outline-none data-[state=closed]:animate-out data-[state=closed]:slide-out-to-bottom data-[state=open]:animate-in data-[state=open]:slide-in-from-bottom md:inset-auto md:right-6 md:bottom-6 md:h-[640px] md:w-[420px] md:rounded-2xl md:border md:shadow-xl"
          >
            <div className="flex items-center justify-between gap-2 border-b px-3 py-2">
              <div className="flex min-w-0 items-center gap-1">
                <DialogPrimitive.Close
                  aria-label="Đóng hỏi đáp"
                  className="grid size-11 shrink-0 place-items-center rounded-lg hover:bg-muted focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
                >
                  <ChevronLeft className="size-6 md:hidden" aria-hidden="true" />
                  <X className="size-5 max-md:hidden" aria-hidden="true" />
                </DialogPrimitive.Close>
                <div className="min-w-0">
                  <DialogPrimitive.Title className="truncate font-heading text-base leading-tight font-semibold">
                    Hỏi đáp an toàn{child ? ` · ${shortName(child.name)}` : ""}
                  </DialogPrimitive.Title>
                  {child && today && <p className="truncate text-sm font-medium text-primary">{formatAgeFull(child.birth_date, today)}</p>}
                </div>
              </div>
              <a
                href="tel:115"
                aria-label="Gọi cấp cứu 115"
                className="flex h-11 shrink-0 items-center gap-1.5 rounded-full bg-destructive px-4 text-sm font-bold text-white focus-visible:ring-3 focus-visible:ring-destructive/40 focus-visible:outline-none"
              >
                <Phone className="size-4" aria-hidden="true" />
                115
              </a>
            </div>
            <ChatPanel />
          </DialogPrimitive.Content>
        </DialogPrimitive.Portal>
      </DialogPrimitive.Root>
    </>
  )
}
