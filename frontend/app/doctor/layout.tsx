import type { Metadata } from "next"

import { DoctorHeader } from "@/components/doctor/doctor-header"

export const metadata: Metadata = {
  title: "PediSafe — Bác sĩ (demo)",
  description: "Trang demo cho bác sĩ nhận các ca cảnh báo và nguy hiểm.",
}

/** Giao diện bác sĩ: tách hẳn khỏi giao diện phụ huynh (không có chọn bé, điều hướng phụ huynh, bong bóng chat). */
export default function DoctorLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <DoctorHeader />
      <main id="main" className="mx-auto w-full max-w-4xl flex-1 px-4 py-6 md:px-6 md:py-8">
        {children}
      </main>
    </>
  )
}
