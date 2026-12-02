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
  program: "tcmr" | "dich_vu"
  required: boolean
  /** "phased" = triển khai theo lộ trình (vd. phế cầu): chưa phải mọi địa phương đều có trong TCMR. */
  rollout: "phased" | null
  /** Quá hạn VÀ đã quá tuổi tiêm bù theo TT 52 → chỉ nhắc hỏi bác sĩ, không tự lập lịch bù. */
  past_catch_up: boolean
  age_note: string | null
  note: string | null
}

export type OptionalVaccine = {
  name: string
  protects_against: string
  note: string
}

export type PendingVaccine = {
  vaccine: string
  disease: string
  source: string
  note: string
}

export type VaccineReference = {
  optional: OptionalVaccine[]
  required_pending_schedule: PendingVaccine[]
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

/** Cờ VÀNG "cần chú ý" (chưa phải cấp cứu) — data/symptom_flags.yaml. Cờ ĐỎ vẫn là type "emergency". */
export type AlertLevel = "none" | "warning"
export type WarningFlag = { code: string; reason: string; advice: string }

export type ChatResult =
  | { type: "emergency"; message: string; reasons: { code: string; reason: string }[]; call: string; case_id: number | null; child_id: number | null; doctor_name: string | null }
  | { type: "dosage_blocked"; message: string; care_cards: CareCard[]; sources: string[]; warnings: string[]; alert_level: AlertLevel; flags: WarningFlag[] }
  | { type: "answer"; message: string; sources: string[]; care_cards: CareCard[]; needs_age: boolean; disclaimer: string; warnings: string[]; alert_level: AlertLevel; flags: WarningFlag[] }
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
