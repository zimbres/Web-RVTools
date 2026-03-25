import { CheckCircle2, XCircle, AlertCircle, MinusCircle } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { cn } from '@/lib/utils'

export interface QuickFilterOption {
  value: string
  label: string
  icon: LucideIcon
  iconClass: string
}

interface Props {
  options: QuickFilterOption[]
  active: string   // current active value, or '' for "all"
  onChange: (value: string) => void  // '' means clear filter
}

export function QuickFilter({ options, active, onChange }: Props) {
  return (
    <div className="flex items-center gap-1">
      <button
        onClick={() => onChange('')}
        className={cn(
          'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium transition-colors',
          active === ''
            ? 'bg-foreground text-background'
            : 'bg-muted text-muted-foreground hover:text-foreground',
        )}
      >
        All
      </button>
      {options.map((opt) => {
        const isActive = active === opt.value
        const Icon = opt.icon
        return (
          <button
            key={opt.value}
            onClick={() => onChange(isActive ? '' : opt.value)}
            className={cn(
              'inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium transition-colors whitespace-nowrap',
              isActive
                ? 'bg-foreground text-background'
                : 'bg-muted text-muted-foreground hover:text-foreground',
            )}
          >
            <Icon className={cn('size-3 shrink-0', isActive ? 'text-background' : opt.iconClass)} />
            {opt.label}
          </button>
        )
      })}
    </div>
  )
}

// ---------------------------------------------------------------------------
// Pre-built filter sets
// ---------------------------------------------------------------------------

export const POWERSTATE_FILTER: QuickFilterOption[] = [
  { value: 'poweredOn',  label: 'Powered On',  icon: CheckCircle2, iconClass: 'text-green-500' },
  { value: 'poweredOff', label: 'Powered Off', icon: XCircle,      iconClass: 'text-red-500'   },
  { value: 'suspended',  label: 'Suspended',   icon: AlertCircle,  iconClass: 'text-amber-400' },
]

export const MAINTENANCE_FILTER: QuickFilterOption[] = [
  { value: 'False', label: 'Normal',      icon: CheckCircle2, iconClass: 'text-green-500' },
  { value: 'True',  label: 'Maintenance', icon: AlertCircle,  iconClass: 'text-amber-400' },
]

export const HEALTH_FILTER: QuickFilterOption[] = [
  { value: 'red',    label: 'Error',   icon: XCircle,      iconClass: 'text-red-500'   },
  { value: 'yellow', label: 'Warning', icon: AlertCircle,  iconClass: 'text-amber-400' },
  { value: 'green',  label: 'OK',      icon: CheckCircle2, iconClass: 'text-green-500' },
]
