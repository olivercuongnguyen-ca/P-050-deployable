import type {
  CaseItem, CasesResponse, ChildCase, Doctor,
  Child, ChatResult, GrowthChartData, MeasurementSaved, Notifications, VaccineReference, VaccineStatus,
} from "./types"

export const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"

// Xác thực demo (chưa phải đăng nhập thật). Phụ huynh: token của gia đình demo, cấu hình khi build.
// Bác sĩ: mã truy cập nhập ở trang /doctor, giữ trong trình duyệt (xem components/doctor/doctor-access-gate.tsx).
const PARENT_TOKEN = process.env.NEXT_PUBLIC_PARENT_TOKEN ?? "demo-parent-token"
let doctorToken = ""
const doctorUnauthorized = new Set<() => void>()

export function setDoctorToken(token: string) {
  doctorToken = token
}

/** Gọi `cb` khi máy chủ từ chối mã bác sĩ (401) — để hiện lại ô nhập mã. */
export function onDoctorUnauthorized(cb: () => void) {
  doctorUnauthorized.add(cb)
  return () => {
    doctorUnauthorized.delete(cb)
  }
}

type Auth = "parent" | "doctor" | "none"

export class ApiError extends Error {
  constructor(message: string, public status: number) {
    super(message)
  }
}

function detailText(detail: unknown): string {
  if (typeof detail === "string") return detail
  if (Array.isArray(detail)) return detail.map((d) => d?.msg ?? "").filter(Boolean).join("; ")
  return "Có lỗi xảy ra"
}

async function request<T>(path: string, init?: RequestInit, auth: Auth = "parent"): Promise<T> {
  const token = auth === "parent" ? PARENT_TOKEN : auth === "doctor" ? doctorToken : ""
  let res: Response
  try {
    res = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...init?.headers,
      },
      cache: "no-store",
    })
  } catch {
    throw new ApiError(`Không kết nối được máy chủ (${API_BASE}). Hãy chạy backend rồi thử lại.`, 0)
  }
  if (!res.ok) {
    let detail: unknown = null
    try {
      detail = (await res.json()).detail
    } catch {}
    if (res.status === 401 && auth === "doctor") doctorUnauthorized.forEach((cb) => cb())
    // 429: backend (src/api/rate_limit.py) trả `detail` tiếng Việt; nếu là 429 từ proxy không có JSON thì dùng câu mặc định.
    const message = detail == null && res.status === 429 ? "Bạn gửi quá nhiều yêu cầu. Vui lòng thử lại sau ít phút." : detailText(detail)
    throw new ApiError(message, res.status)
  }
  return res.json() as Promise<T>
}

const q = (today: string) => `?today=${encodeURIComponent(today)}`

export const getChildren = (today: string) => request<Child[]>(`/children${q(today)}`)
export const addChild = (values: { name: string; sex: "boys" | "girls"; birthDate: string }, today: string) =>
  request<Child>(`/children${q(today)}`, {
    method: "POST",
    body: JSON.stringify({ name: values.name, sex: values.sex, birth_date: values.birthDate }),
  })
export const getNotifications = (today: string, childId?: number) =>
  request<Notifications>(`/notifications${q(today)}${childId ? `&child_id=${childId}` : ""}`)
export const getVaccines = (id: number, today: string) =>
  request<VaccineStatus[]>(`/children/${id}/vaccines${q(today)}`)
export const getVaccineReference = () => request<VaccineReference>(`/vaccines/optional`)
export const markVaccinated = (id: number, vaccine: string, dose: number, givenOn: string, today: string) =>
  request(`/children/${id}/vaccinations${q(today)}`, {
    method: "POST",
    body: JSON.stringify({ vaccine, dose, given_on: givenOn }),
  })
export const unmarkVaccinated = (id: number, vaccine: string, dose: number) =>
  request(`/children/${id}/vaccinations?vaccine=${encodeURIComponent(vaccine)}&dose=${dose}`, { method: "DELETE" })
export const getGrowthChart = (id: number, today: string) =>
  request<GrowthChartData>(`/children/${id}/growth-chart${q(today)}`)
export const addMeasurement = (
  id: number,
  values: { weightKg?: number | null; heightCm?: number | null },
  measuredOn: string,
  today: string,
) =>
  request<MeasurementSaved>(`/children/${id}/measurements${q(today)}`, {
    method: "POST",
    body: JSON.stringify({ weight_kg: values.weightKg ?? null, height_cm: values.heightCm ?? null, measured_on: measuredOn }),
  })
export const sendChat = (message: string, childId: number | null, today: string, context: string[] = []) =>
  request<ChatResult>(`/chat`, {
    method: "POST",
    body: JSON.stringify({ message, child_id: childId, today, context }),
  })

export const getDoctorProfile = () => request<Doctor & { online: boolean; demo: boolean }>("/doctor/profile", undefined, "none")
export const getCases = () => request<CasesResponse>("/cases", undefined, "doctor")
export const markCaseSeen = (id: number) => request<CaseItem>(`/cases/${id}/seen`, { method: "POST" }, "doctor")
export const replyToCase = (id: number, message: string) =>
  request<CaseItem>(`/cases/${id}/reply`, { method: "POST", body: JSON.stringify({ message }) }, "doctor")
export const getChildCases = (childId: number) => request<{ doctor: Doctor; items: ChildCase[] }>(`/children/${childId}/cases`)
/** Phụ huynh theo dõi một ca của bé mình (đang chờ / bác sĩ đã xem / đã nhắn lại). */
export const getChildCase = (childId: number, caseId: number) => request<ChildCase>(`/children/${childId}/cases/${caseId}`)
