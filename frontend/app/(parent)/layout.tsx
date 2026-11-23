import { AppProvider } from "@/components/app-provider"
import { BottomNav } from "@/components/bottom-nav"
import { ChatBubble } from "@/components/chat/chat-bubble"
import { ChatProvider } from "@/components/chat/chat-provider"
import { Header } from "@/components/header"

/** Giao diện phụ huynh: tiêu đề + chọn bé + điều hướng + bong bóng chat. */
export default function ParentLayout({ children }: { children: React.ReactNode }) {
  return (
    <AppProvider>
      <ChatProvider>
        <Header />
        <main id="main" className="mx-auto w-full max-w-4xl flex-1 px-4 py-6 pb-28 md:px-6 md:py-8 md:pb-8">
          <div className="md:rounded-3xl md:border md:bg-card/70 md:p-8 md:shadow-sm">{children}</div>
        </main>
        <footer className="mx-auto w-full max-w-4xl px-4 pb-28 text-sm text-muted-foreground md:px-6 md:pb-8">
          PediSafe là công cụ tham khảo, không thay thế bác sĩ. Khi bé có dấu hiệu nguy hiểm, hãy gọi{" "}
          <a href="tel:115" className="font-semibold text-destructive underline underline-offset-4">
            115
          </a>
          .
        </footer>
        <BottomNav />
        <ChatBubble />
      </ChatProvider>
    </AppProvider>
  )
}
