import { ChildHero } from "@/components/child-hero"
import { DoctorCasesCard } from "@/components/doctor-cases-card"
import { GrowthSummaryCard } from "@/components/growth-summary-card"
import { NextActionCard } from "@/components/next-action-card"

export default function Home() {
  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-8">
      <ChildHero />
      <DoctorCasesCard />
      <NextActionCard />
      <GrowthSummaryCard />
    </div>
  )
}
