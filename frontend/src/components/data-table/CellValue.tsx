/**
 * Renders a table cell value with optional status chip for well-known columns.
 * Chip style: neutral pill + colored icon — clean, like a task-status badge.
 */
import { CheckCircle2, XCircle, AlertCircle, MinusCircle, HelpCircle } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

type Tone = 'green' | 'red' | 'yellow' | 'blue' | 'gray'

interface ChipDef {
  label?: string     // override display text; if absent, shows raw value (title-cased)
  tone: Tone
  icon: LucideIcon
}

// ---------------------------------------------------------------------------
// Icon + colour per tone
// ---------------------------------------------------------------------------

const ICON_CLASS: Record<Tone, string> = {
  green:  'text-green-500',
  red:    'text-red-500',
  yellow: 'text-amber-400',
  blue:   'text-blue-500',
  gray:   'text-muted-foreground/50',
}

const ICONS: Record<Tone, LucideIcon> = {
  green:  CheckCircle2,
  red:    XCircle,
  yellow: AlertCircle,
  blue:   AlertCircle,
  gray:   MinusCircle,
}

// ---------------------------------------------------------------------------
// Value maps per column
// ---------------------------------------------------------------------------

type ValueMap = Record<string, ChipDef>

const mkChip = (tone: Tone, label?: string, icon?: LucideIcon): ChipDef => ({
  tone, label, icon: icon ?? ICONS[tone],
})

const POWERSTATE: ValueMap = {
  poweredon:  mkChip('green',  'Powered On'),
  poweredoff: mkChip('red',    'Powered Off'),
  suspended:  mkChip('yellow', 'Suspended'),
}

const CONNECTION_STATE: ValueMap = {
  connected:     mkChip('green',  'Connected'),
  disconnected:  mkChip('red',    'Disconnected'),
  inaccessible:  mkChip('red',    'Inaccessible'),
  notresponding: mkChip('yellow', 'Not Responding'),
  orphaned:      mkChip('yellow', 'Orphaned'),
}

const TOOLS_STATUS: ValueMap = {
  toolsok:           mkChip('green',  'OK'),
  toolsold:          mkChip('yellow', 'Outdated'),
  toolsnotrunning:   mkChip('yellow', 'Not Running'),
  toolsnotinstalled: mkChip('red',    'Not Installed'),
}

const TOOLS_RUNNING: ValueMap = {
  guesttoolsrunning:          mkChip('green',  'Running'),
  guesttoolsnotrunning:       mkChip('red',    'Not Running'),
  guesttoolsexecutingscripts: mkChip('yellow', 'Exec Scripts'),
}

const BOOL_OK: ValueMap = {
  true:  mkChip('green', 'Yes'),
  false: mkChip('gray',  'No'),
  yes:   mkChip('green', 'Yes'),
  no:    mkChip('gray',  'No'),
}

const BOOL_BAD: ValueMap = {   // true = bad (template, consolidation needed, etc.)
  true:  mkChip('red',    'Yes'),
  false: mkChip('gray',   'No'),
}

const MAINTENANCE: ValueMap = {
  true:  mkChip('yellow', 'Maintenance'),
  false: mkChip('green',  'Normal'),
}

const HEALTH_TYPE: ValueMap = {
  red:     mkChip('red',    'Error'),
  yellow:  mkChip('yellow', 'Warning'),
  green:   mkChip('green',  'OK'),
  gray:    mkChip('gray',   'Unknown'),
  error:   mkChip('red',    'Error'),
  warning: mkChip('yellow', 'Warning'),
  info:    mkChip('blue',   'Info'),
}

// ---------------------------------------------------------------------------
// Column → value map
// ---------------------------------------------------------------------------

const COLUMN_MAP: Record<string, ValueMap> = {
  'powerstate':           POWERSTATE,
  'connection state':     CONNECTION_STATE,
  'guest state':          CONNECTION_STATE,
  'tools status':         TOOLS_STATUS,
  'tools running status': TOOLS_RUNNING,
  'template':             BOOL_BAD,
  'consolidation needed': BOOL_BAD,
  'maintenance mode':     MAINTENANCE,
  'accessible':           BOOL_OK,
  'thin provisioned':     BOOL_OK,
  'connected':            BOOL_OK,
  'start connected':      BOOL_OK,
  'drs enabled':          BOOL_OK,
  'ha enabled':           BOOL_OK,
  'message type':         HEALTH_TYPE,
  'status':               HEALTH_TYPE,
}

// ---------------------------------------------------------------------------

interface Props {
  col: string
  val: string
}

export function CellValue({ col, val }: Props) {
  if (!val) return null

  const map = COLUMN_MAP[col.toLowerCase()]
  const chip = map?.[val.toLowerCase()]

  if (!chip) {
    return (
      <span className="truncate block max-w-xs" title={val}>{val}</span>
    )
  }

  const Icon = chip.icon
  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-full bg-muted px-2.5 py-0.5 text-xs font-medium text-foreground whitespace-nowrap"
      title={val}
    >
      <Icon className={`size-3.5 shrink-0 ${ICON_CLASS[chip.tone]}`} />
      {chip.label ?? val}
    </span>
  )
}
