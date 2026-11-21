"use client"

import { useCallback, useEffect, useRef, useState } from "react"

import { useApp } from "@/components/app-provider"
import { getGrowthChart, getVaccines } from "@/lib/api"
import type { GrowthChartData, VaccineStatus } from "@/lib/types"

type Loaded<T> = { key: string; value: T }

/** Tải dữ liệu theo (bé, ngày demo). Chỉ nhận kết quả của lần gọi mới nhất, và không hiện dữ liệu của bé khác. */
function useChildData<T>(fetcher: (childId: number, today: string) => Promise<T>) {
  const { child, today, version } = useApp()
  const childId = child?.id
  const key = childId && today ? `${childId}|${today}` : ""
  const [state, setState] = useState<Loaded<T> | null>(null)
  const [error, setError] = useState<string | null>(null)
  const seq = useRef(0)

  const reload = useCallback(() => {
    if (!childId || !today) return Promise.resolve()
    const mine = ++seq.current
    return fetcher(childId, today)
      .then((value) => {
        if (mine !== seq.current) return
        setState({ key: `${childId}|${today}`, value })
        setError(null)
      })
      .catch((e: Error) => {
        if (mine === seq.current) setError(e.message)
      })
  }, [childId, today, fetcher])

  useEffect(() => {
    reload()
  }, [reload, version])

  const data = state && state.key === key ? state.value : null
  return { data, error, reload, loading: data === null && !error }
}

export const useVaccines = () => useChildData<VaccineStatus[]>(getVaccines)
export const useGrowth = () => useChildData<GrowthChartData>(getGrowthChart)
