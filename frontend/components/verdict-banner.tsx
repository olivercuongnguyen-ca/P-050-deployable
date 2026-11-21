import { CircleCheck, Info, TriangleAlert } from "lucide-react"

import type { Verdict } from "@/lib/growth-text"

const STYLE = {
  success: { box: "bg-success-soft text-success", Icon: CircleCheck },
  warning: { box: "bg-warning-soft text-warning", Icon: TriangleAlert },
  danger: { box: "bg-destructive text-white", Icon: TriangleAlert },
  neutral: { box: "bg-muted text-foreground", Icon: Info },
} as const

export function VerdictBanner({ verdict }: { verdict: Verdict }) {
  const { box, Icon } = STYLE[verdict.tone]
  return (
    <div role={verdict.tone === "danger" ? "alert" : "status"} className={`flex flex-col gap-1.5 rounded-xl p-4 ${box}`}>
      <p className="flex items-center gap-2 font-heading text-lg font-semibold">
        <Icon className="size-5 shrink-0" aria-hidden="true" />
        {verdict.headline}
      </p>
      {verdict.lines.map((l) => (
        <p key={l}>{l}</p>
      ))}
    </div>
  )
}
