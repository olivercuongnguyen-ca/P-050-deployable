import type {
  CaseItem, CasesResponse, ChildCase, Doctor,
  Child, ChatResult, GrowthChartData, MeasurementSaved, Notifications, VaccineStatus,
} from "./types"

export const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"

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

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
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
    throw new ApiError(detailText(detail), res.status)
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
export const markVaccinated = (id: number, vaccineId: string, dose: number, givenOn: string, today: string) =>
  request(`/children/${id}/vaccinations${q(today)}`, {
    method: "POST",
    body: JSON.stringify({ vaccine_id: vaccineId, dose, given_on: givenOn }),
  })
export const unmarkVaccinated = (id: number, vaccineId: string, dose: number) =>
  request(`/children/${id}/vaccinations?vaccine_id=${encodeURIComponent(vaccineId)}&dose=${dose}`, { method: "DELETE" })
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

export const getDoctorProfile = () => request<Doctor & { online: boolean; demo: boolean }>("/doctor/profile")
export const getCases = () => request<CasesResponse>("/cases")
export const getCase = (id: number) => request<CaseItem>(`/cases/${id}`)
export const markCaseSeen = (id: number) => request<CaseItem>(`/cases/${id}/seen`, { method: "POST" })
export const replyToCase = (id: number, message: string) =>
  request<CaseItem>(`/cases/${id}/reply`, { method: "POST", body: JSON.stringify({ message }) })
export const getChildCases = (childId: number) => request<{ doctor: Doctor; items: ChildCase[] }>(`/children/${childId}/cases`)
