"use client"

import { useCallback, useEffect, useRef, useState } from "react"

/** Gọi lại `fetcher` mỗi `intervalMs` ms (demo "kết nối trực tiếp" không cần WebSocket). */
export function usePolling<T>(
  fetcher: () => Promise<T>,
  intervalMs: number,
  options: { enabled?: boolean; onData?: (prev: T | null, next: T) => void; stopWhen?: (data: T) => boolean } = {},
) {
  const { enabled = true, onData, stopWhen } = options
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [updatedAt, setUpdatedAt] = useState<number | null>(null)
  const prev = useRef<T | null>(null)
  const fetcherRef = useRef(fetcher)
  const onDataRef = useRef(onData)
  const stopWhenRef = useRef(stopWhen)
  const stopped = useRef(false)
  useEffect(() => {
    fetcherRef.current = fetcher
    onDataRef.current = onData
    stopWhenRef.current = stopWhen
  })

  const load = useCallback(
    () =>
      fetcherRef
        .current()
        .then((next) => {
          onDataRef.current?.(prev.current, next)
          prev.current = next
          if (stopWhenRef.current?.(next)) stopped.current = true // dữ liệu đã "chốt": ngừng gọi lại
          setData(next)
          setError(null)
          setUpdatedAt(Date.now())
        })
        .catch((e: Error) => setError(e.message)),
    [],
  )

  useEffect(() => {
    if (!enabled) return
    void load()
    const id = setInterval(() => {
      if (!stopped.current) void load()
    }, intervalMs)
    return () => clearInterval(id)
  }, [enabled, intervalMs, load])

  return { data, error, updatedAt, reload: load }
}
