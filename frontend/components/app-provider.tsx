"use client"

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react"

import { getChildren, getNotifications } from "@/lib/api"
import { toLocalISO } from "@/lib/format"
import { usePersisted } from "@/lib/use-persisted"
import type { Child, Notifications } from "@/lib/types"

type Ctx = {
  ready: boolean
  today: string
  setToday: (d: string) => void
  children: Child[]
  child: Child | null
  setChildId: (id: number) => void
  notifications: Notifications | null
  error: string | null
  version: number
  refresh: () => void
}

const AppContext = createContext<Ctx | null>(null)

export function AppProvider({ children: page }: { children: React.ReactNode }) {
  // Ngày demo mặc định là hôm nay; ngày và bé được chọn sẽ được nhớ trong trình duyệt.
  const [today, setToday] = usePersisted("pedisafe.today", () => toLocalISO(new Date()))
  const [storedChild, setChildId] = usePersisted("pedisafe.childId", () => "")
  const [kids, setKids] = useState<Child[]>([])
  const [notifications, setNotifications] = useState<Notifications | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [version, setVersion] = useState(0)

  useEffect(() => {
    if (!today) return
    let cancelled = false
    Promise.all([getChildren(today), getNotifications(today)])
      .then(([c, n]) => {
        if (cancelled) return
        setKids(c)
        setNotifications(n)
        setError(null)
      })
      .catch((e: Error) => !cancelled && setError(e.message))
    return () => {
      cancelled = true
    }
  }, [today, version])

  const selectChild = useCallback((id: number) => setChildId(String(id)), [setChildId])
  const changeToday = useCallback((d: string) => d && setToday(d), [setToday])
  const refresh = useCallback(() => setVersion((v) => v + 1), [])
  const child = kids.find((k) => k.id === Number(storedChild)) ?? kids[0] ?? null

  const value = useMemo<Ctx>(
    () => ({
      ready: Boolean(today) && kids.length > 0,
      today,
      setToday: changeToday,
      children: kids,
      child,
      setChildId: selectChild,
      notifications,
      error,
      version,
      refresh,
    }),
    [today, changeToday, kids, child, selectChild, notifications, error, version, refresh],
  )
  return <AppContext.Provider value={value}>{page}</AppContext.Provider>
}

export function useApp(): Ctx {
  const ctx = useContext(AppContext)
  if (!ctx) throw new Error("useApp phải nằm trong <AppProvider>")
  return ctx
}
