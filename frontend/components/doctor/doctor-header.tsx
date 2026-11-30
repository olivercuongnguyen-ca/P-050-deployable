"use client"

import { ShieldCheck, Stethoscope } from "lucide-react"
import Link from "next/link"

import { getDoctorProfile } from "@/lib/api"
import { usePolling } from "@/lib/use-polling"

export function DoctorHeader() {
  const { data: doctor } = usePolling(getDoctorProfile, 60_000)

  return (
    <header className="border-b bg-card">
      <div className="mx-auto flex w-full max-w-4xl flex-col gap-3 px-4 py-3 md:px-6">
        <div className="flex items-center justify-between gap-3">
          <Link href="/doctor" className="flex items-center gap-2 font-heading text-lg font-bold text-primary sm:text-xl">
            <ShieldCheck className="size-6 sm:size-7" aria-hidden="true" />
            PediSafe <span className="font-medium text-muted-foreground">· Dành cho bác sĩ</span>
          </Link>
          <Link href="/" className="flex h-11 items-center rounded-lg px-3 text-sm font-medium text-primary hover:bg-muted">
            Về trang phụ huynh
          </Link>
        </div>
        <div className="flex items-center gap-3 rounded-xl bg-secondary p-3" aria-label="Hồ sơ bác sĩ">
          <span aria-hidden="true" className="grid size-12 shrink-0 place-items-center rounded-full bg-primary text-primary-foreground">
            <Stethoscope className="size-6" />
          </span>
          <div className="min-w-0">
            <p className="font-heading text-lg leading-tight font-semibold">{doctor?.name ?? "Đang tải…"}</p>
            <p className="text-muted-foreground">
              {doctor ? `${doctor.specialty} · ${doctor.place}` : ""}
            </p>
          </div>
          {doctor?.online && (
            <span className="ml-auto flex shrink-0 items-center gap-1.5 text-sm font-medium text-success">
              <span aria-hidden="true" className="size-2.5 rounded-full bg-success" />
              Trực tuyến
            </span>
          )}
        </div>
        <p className="text-sm text-muted-foreground">
          Trang demo: một hồ sơ bác sĩ, vào bằng mã truy cập. Ca được gửi tới đây tự động khi hệ thống phát hiện dấu hiệu nguy hiểm trong tin nhắn hoặc
          cảnh báo tăng trưởng.
        </p>
      </div>
    </header>
  )
}
