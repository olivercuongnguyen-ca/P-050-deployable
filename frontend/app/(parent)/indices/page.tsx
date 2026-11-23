import { ChevronLeft } from "lucide-react"
import Link from "next/link"

import { ChildLine } from "@/components/child-line"
import { IndicesForm } from "@/components/indices-form"

export default function IndicesPage() {
  return (
    <div className="mx-auto flex max-w-xl flex-col gap-5">
      <div className="flex items-center gap-3">
        <Link
          href="/growth"
          aria-label="Quay lại"
          className="grid size-11 shrink-0 place-items-center rounded-full border bg-card hover:bg-muted focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
        >
          <ChevronLeft className="size-5" aria-hidden="true" />
        </Link>
        <div>
          <h1 className="font-heading text-2xl font-bold">Thêm chỉ số</h1>
          <p className="text-muted-foreground">
            <ChildLine />
          </p>
        </div>
      </div>
      <IndicesForm />
    </div>
  )
}
