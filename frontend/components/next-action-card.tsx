"use client"

import { CircleCheck, Clock, Info, TriangleAlert } from "lucide-react"
import Link from "next/link"

import { useApp } from "@/components/app-provider"
import { Skeleton } from "@/components/ui/skeleton"
import { shortName } from "@/lib/format"
import { useVaccines } from "@/lib/hooks"
import { nextActions } from "@/lib/next-action"

const TONE = {
  danger: { box: "bg-destructive text-white", Icon: TriangleAlert },
  warning: { box: "bg-warning-soft text-warning", Icon: Clock },
  info: { box: "bg-secondary text-foreground", Icon: Info },
  success: { box: "bg-success-soft text-success", Icon: CircleCheck },
} as const

export function NextActionCard() {
  const { child } = useApp()
  const { data, error } = useVaccines()

  return (
    <section aria-labelledby="todo-title" className="flex flex-col gap-3">
      <h2 id="todo-title" className="font-heading text-xl font-semibold">
        Việc cần làm
      </h2>
      {error && (
        <p role="alert" className="rounded-lg bg-destructive/10 p-3 text-destructive">
          {error}
        </p>
      )}
      {!data && !error && <Skeleton className="h-28 w-full" aria-busy="true" />}
      {data &&
        child &&
        nextActions(data, shortName(child.name)).map((a) => {
          const { box, Icon } = TONE[a.tone]
          return (
            <div key={a.title} role={a.tone === "danger" ? "alert" : undefined} className={`flex flex-col gap-1.5 rounded-xl p-4 ${box}`}>
              <p className="flex items-center gap-2 font-heading text-lg font-semibold">
                <Icon className="size-5 shrink-0" aria-hidden="true" />
                {a.title}
              </p>
              <p className="text-base">{a.text}</p>
            </div>
          )
        })}
      <Link href="/vaccines" className="flex h-11 items-center font-medium text-primary underline-offset-4 hover:underline">
        Xem sổ tiêm chủng đầy đủ →
      </Link>
    </section>
  )
}
