import { GrowthCard } from "@/components/growth-card"
import { VaccineCard } from "@/components/vaccine-card"

export default function Home() {
  return (
    <div className="grid items-start gap-6 lg:grid-cols-2">
      <h1 className="sr-only">Theo dõi tiêm chủng và tăng trưởng</h1>
      <VaccineCard />
      <GrowthCard />
    </div>
  )
}
