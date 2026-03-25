import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import type { AlertsSummary } from '@/types/api'

interface Props {
  alerts: AlertsSummary
}

export function AlertsCard({ alerts }: Props) {
  const items = [
    { label: 'Snapshots older than 7 days', value: alerts.old_snapshots, warn: alerts.old_snapshots > 0 },
    { label: 'Powered-off VMs', value: alerts.powered_off_vms, warn: false },
    { label: 'Health issues', value: alerts.health_issues, warn: alerts.health_issues > 0 },
  ]

  return (
    <Card>
      <CardHeader className="pb-2">
        <CardTitle className="text-sm">Alerts</CardTitle>
      </CardHeader>
      <CardContent className="space-y-2">
        {items.map(({ label, value, warn }) => (
          <div key={label} className="flex justify-between text-sm">
            <span className="text-muted-foreground">{label}</span>
            <span className={warn ? 'text-orange-500 font-semibold' : 'text-foreground'}>{value}</span>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
