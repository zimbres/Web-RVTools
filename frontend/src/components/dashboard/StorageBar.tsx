import type { DatastoreItem } from '@/types/api'
import { formatMib } from '@/lib/utils'

interface Props {
  datastores: DatastoreItem[]
}

export function StorageBar({ datastores }: Props) {
  return (
    <div className="space-y-3">
      {datastores.map((ds) => (
        <div key={ds.name}>
          <div className="flex justify-between text-xs mb-1">
            <span className="truncate max-w-[60%] font-medium">{ds.name}</span>
            <span className="text-muted-foreground">
              {formatMib(ds.free_mib)} free / {formatMib(ds.capacity_mib)}
            </span>
          </div>
          <div className="h-2 bg-muted rounded-full overflow-hidden">
            <div
              className={ds.free_pct < 15 ? 'h-full bg-red-500 rounded-full' : 'h-full bg-primary rounded-full'}
              style={{ width: `${100 - ds.free_pct}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  )
}
