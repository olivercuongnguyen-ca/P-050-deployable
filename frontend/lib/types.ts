export type Child = {
  id: number
  name: string
  sex: "boys" | "girls"
  birth_date: string
  age_days: number
  age_months: number
}

export type VaccineStatusName = "done" | "due_soon" | "overdue" | "upcoming"

export type VaccineStatus = {
  vaccine: string
  dose: number
  due_date: string
  days_until: number
  status: VaccineStatusName
  disease_short: string
  protects_against: string
  age_days: number
  given_on: string | null
}

export type NotificationItem = VaccineStatus & { child_id: number; child_name: string }

export type Notifications = {
  today: string
  count: number
  due_soon: number
  overdue: number
  items: NotificationItem[]
}

export type GrowthPoint = { age_days: number; weight_kg: number; z: number; percentile: number }

export type GrowthChartData = {
  child: Child
  ages_days: number[]
  curves: Record<"3" | "15" | "50" | "85" | "97", number[]>
  points: GrowthPoint[]
  flags: { code: string; message: string }[]
  summary: string | null
}

export type MeasurementSaved = {
  replaced: boolean
  weight_kg: number
  age_days: number
  z: number
  percentile: number
  flags: { code: string; message: string }[]
}

export type CareCard = {
  id: string
  title: string
  steps: string[]
  when_to_see_doctor: string[]
  source: string
  verified: boolean
}

export type ChatResult =
  | { type: "emergency"; message: string; reasons: { code: string; reason: string }[]; call: string }
  | { type: "dosage_blocked"; message: string; care_cards: CareCard[]; sources: string[] }
  | { type: "answer"; message: string; sources: string[]; care_cards: CareCard[]; needs_age: boolean; disclaimer: string }
  | { type: "clarify"; message: string; reason: string; options: { label: string; text: string }[] }
  | { type: "child_status"; title: string; tone: "ok" | "watch" | "alert"; sections: StatusSection[]; disclaimer: string }

export type StatusSection = {
  heading: string
  headline: string | null
  tone: "ok" | "info" | "watch" | "alert"
  lines: string[]
  link: { label: string; href: string } | null
}
