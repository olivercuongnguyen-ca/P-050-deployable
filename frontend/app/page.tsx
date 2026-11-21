import { GrowthSummaryCard } from "@/components/growth-summary-card"
import { HomeShortcuts } from "@/components/home-shortcuts"
import { NextActionCard } from "@/components/next-action-card"

export default function Home() {
  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-8">
      <h1 className="sr-only">Trang chủ</h1>
      <NextActionCard />
      <GrowthSummaryCard />
      <HomeShortcuts />
    </div>
  )
}
