import { DoctorAccessGate } from "@/components/doctor/doctor-access-gate"
import { DoctorDashboard } from "@/components/doctor/doctor-dashboard"

export default function DoctorPage() {
  return (
    <DoctorAccessGate>
      <DoctorDashboard />
    </DoctorAccessGate>
  )
}
