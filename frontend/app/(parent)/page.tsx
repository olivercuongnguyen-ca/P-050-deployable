import { ChildHero } from "@/components/child-hero"
import { QuickActions } from "@/components/quick-actions"
import { DoctorCasesCard } from "@/components/doctor-cases-card"
import { GrowthSummaryCard } from "@/components/growth-summary-card"
import { NextActionCard } from "@/components/next-action-card"

export default function Home() {
  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-8">
      <div className="hidden md:block">
        <ChildHero />
      </div>
      <QuickActions />
      <NextActionCard />
      <DoctorCasesCard />
      <GrowthSummaryCard />
    </div>
  )
}
