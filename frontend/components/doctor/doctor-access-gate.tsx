"use client"

import { KeyRound, LogOut } from "lucide-react"
import { useEffect, useState } from "react"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { onDoctorUnauthorized, setDoctorToken } from "@/lib/api"
import { usePersisted } from "@/lib/use-persisted"

const KEY = "pedisafe.doctorToken"

/** Trang bác sĩ chỉ mở khi có mã truy cập (máy chủ kiểm tra; sai mã => hỏi lại). Demo, chưa phải đăng nhập thật. */
export function DoctorAccessGate({ children }: { children: React.ReactNode }) {
  const [token, setToken] = usePersisted(KEY, () => "")
  const [draft, setDraft] = useState("")
  const [rejected, setRejected] = useState(false)
  setDoctorToken(token) // trước khi bảng điều khiển bắt đầu gọi API

  useEffect(
    () =>
      onDoctorUnauthorized(() => {
        setRejected(true)
        setToken("")
      }),
    [setToken],
  )

  if (token) {
    return (
      <div className="flex flex-col gap-3">
        <div className="flex justify-end">
          <Button variant="ghost" onClick={() => setToken("")}>
            <LogOut aria-hidden="true" />
            Thoát
          </Button>
        </div>
        {children}
      </div>
    )
  }

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault()
        if (!draft.trim()) return
        setRejected(false)
        setToken(draft.trim())
        setDraft("")
      }}
      className="mx-auto flex w-full max-w-sm flex-col gap-3 rounded-2xl border bg-card p-5"
    >
      <h1 className="flex items-center gap-2 font-heading text-xl font-bold">
        <KeyRound className="size-5 text-primary" aria-hidden="true" />
        Mã truy cập bác sĩ
      </h1>
      <Label htmlFor="doctor-token">Nhập mã để xem và trả lời các ca</Label>
      <Input
        id="doctor-token"
        type="password"
        autoComplete="current-password"
        value={draft}
        onChange={(e) => setDraft(e.target.value)}
      />
      {rejected && (
        <p role="alert" className="text-destructive">
          Mã không đúng hoặc đã hết hiệu lực. Hãy nhập lại.
        </p>
      )}
      <Button type="submit" disabled={!draft.trim()}>
        Vào trang bác sĩ
      </Button>
    </form>
  )
}
