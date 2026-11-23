import { useCallback, useSyncExternalStore } from "react"

// Bộ nhớ tạm dự phòng khi localStorage bị chặn (chế độ riêng tư...). Mọi truy cập đều bọc try/catch.
const memory = new Map<string, string>()
const listeners = new Set<() => void>()

function read(key: string): string | null {
  const m = memory.get(key)
  if (m !== undefined) return m
  try {
    return window.localStorage.getItem(key)
  } catch {
    return null
  }
}

function subscribe(cb: () => void) {
  listeners.add(cb)
  window.addEventListener("storage", cb)
  return () => {
    listeners.delete(cb)
    window.removeEventListener("storage", cb)
  }
}

/** Giá trị chuỗi lưu bền theo trình duyệt. Server render trả "" (tránh lệch hydration). */
export function usePersisted(key: string, fallback: () => string): [string, (v: string) => void] {
  const value = useSyncExternalStore(
    subscribe,
    () => read(key) ?? fallback(),
    () => "",
  )
  const set = useCallback(
    (v: string) => {
      memory.set(key, v)
      try {
        window.localStorage.setItem(key, v)
      } catch {}
      listeners.forEach((l) => l())
    },
    [key],
  )
  return [value, set]
}

const noopSubscribe = () => () => {}

/** Ngày thật của máy (YYYY-MM-DD). Server render trả "" để không đọc giờ hiện tại lúc prerender. */
export function useRealToday(toISO: (d: Date) => string): string {
  return useSyncExternalStore(noopSubscribe, () => toISO(new Date()), () => "")
}

/** Số phút kể từ epoch (Server render trả 0). Đổi mỗi phút: dùng để tính "vừa xong" mà không đọc giờ trong lúc render. */
export function useNowMinute(): number {
  return useSyncExternalStore(
    (cb) => {
      const id = setInterval(cb, 30_000)
      return () => clearInterval(id)
    },
    () => Math.floor(Date.now() / 60_000),
    () => 0,
  )
}
