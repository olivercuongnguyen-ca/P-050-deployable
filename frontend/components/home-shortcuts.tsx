import { ChartLine, MessageCircle, Phone, Syringe } from "lucide-react"
import Link from "next/link"

const TILES = [
  { href: "/vaccines", label: "Sổ tiêm chủng", icon: Syringe },
  { href: "/growth", label: "Tăng trưởng", icon: ChartLine },
  { href: "/chat", label: "Hỏi đáp", icon: MessageCircle },
]

export function HomeShortcuts() {
  const tile =
    "flex min-h-24 flex-col items-center justify-center gap-2 rounded-xl border bg-card p-3 text-center font-medium hover:bg-muted focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
  return (
    <nav aria-label="Lối tắt" className="grid grid-cols-2 gap-3 md:grid-cols-4">
      {TILES.map(({ href, label, icon: Icon }) => (
        <Link key={href} href={href} className={tile}>
          <Icon className="size-7 text-primary" aria-hidden="true" />
          {label}
        </Link>
      ))}
      <a href="tel:115" className={`${tile} border-destructive/40 text-destructive`}>
        <Phone className="size-7" aria-hidden="true" />
        Gọi cấp cứu 115
      </a>
    </nav>
  )
}
