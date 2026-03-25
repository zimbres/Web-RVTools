import { Card, CardContent } from '@/components/ui/card'
import { cn } from '@/lib/utils'

interface Props {
  label: string
  value: string | number
  sub?: string
  accent?: 'blue' | 'green' | 'red' | 'orange' | 'purple'
}

const accentMap = {
  blue: 'text-blue-500',
  green: 'text-green-500',
  red: 'text-red-500',
  orange: 'text-orange-500',
  purple: 'text-purple-500',
}

export function KpiCard({ label, value, sub, accent = 'blue' }: Props) {
  return (
    <Card>
      <CardContent className="pt-4 pb-3">
        <p className="text-xs text-muted-foreground uppercase tracking-wide">{label}</p>
        <p className={cn('text-3xl font-bold mt-1', accentMap[accent])}>{value}</p>
        {sub && <p className="text-xs text-muted-foreground mt-1">{sub}</p>}
      </CardContent>
    </Card>
  )
}
