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
        <BottomNav />
        <ChatBubble />
      </ChatProvider>
    </AppProvider>
  )
}
