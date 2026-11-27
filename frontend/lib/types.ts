export type Child = {
  id: number
  name: string
  sex: "boys" | "girls"
  birth_date: string
  age_days: number
  age_months: number
}

/** available: mũi dịch vụ đã đến tuổi hoặc mũi "tiêm khi cần"; not_needed: bé đã chọn phương án khác cùng nhóm. */
export type VaccineStatusName = "done" | "due_soon" | "overdue" | "upcoming" | "available" | "not_needed"

export type VaccineStatus = {
  /** khóa ổn định (cùng với dose); `vaccine` chỉ là tên hiển thị */
  vaccine_id: string
  vaccine: string
  dose: number
  /** null: tiêm khi cần (theo nguy cơ), không có ngày dự kiến */
  due_date: string | null
  days_until: number | null
  status: VaccineStatusName
  disease_short: string
  protects_against: string
  age_days: number | null
  given_on: string | null
  /** tcmr: miễn phí (Tiêm chủng mở rộng); dich_vu: tự chọn, có phí */
  program: "tcmr" | "dich_vu"
  optional: boolean
  note: string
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
  height_points: { age_days: number; height_cm: number }[]
}

export type MeasurementSaved = {
  case_id: number | null
  replaced: boolean
  height_replaced?: boolean
  weight_kg: number | null
  height_cm: number | null
  age_days: number
  z: number | null
  percentile: number | null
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
  | { type: "emergency"; message: string; reasons: { code: string; reason: string }[]; call: string; case_id: number | null; doctor_name: string | null }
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

export type Doctor = { name: string; specialty: string; place: string }
export type CaseStatus = "new" | "seen" | "replied"
export type ChildCase = {
  id: number
  child_id: number
  severity: "emergency" | "warning"
  source: string
  title: string
  summary: string
  reasons: string[]
  parent_message: string
  on_date: string
  created_at: string
  status: CaseStatus
  seen_at: string | null
  doctor_reply: string | null
  replied_at: string | null
}
export type CaseItem = ChildCase & {
  child: Child
  latest_weight_kg: number | null
  latest_weight_age_days: number | null
  overdue_vaccines: number
}
export type CasesResponse = {
  doctor: Doctor
  counts: { new: number; emergency_open: number; warning_open: number; replied: number }
  items: CaseItem[]
}
