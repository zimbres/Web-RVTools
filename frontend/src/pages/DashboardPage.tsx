import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useDashboard, useSource } from '@/api/client'
import { KpiCard } from '@/components/dashboard/KpiCard'
import { AlertsCard } from '@/components/dashboard/AlertsCard'
import { StorageBar } from '@/components/dashboard/StorageBar'

export function DashboardPage() {
  const { data: source } = useSource()
  const connected = source?.connected ?? false
  const { data, isLoading } = useDashboard(connected)

  if (!connected) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-4 text-center">
        <p className="text-muted-foreground text-lg">No data loaded</p>
        <p className="text-muted-foreground text-sm">Upload RVTools CSV files or connect to vCenter using the toolbar above.</p>
      </div>
    )
  }

  if (isLoading || !data) return <p className="text-muted-foreground">Loading…</p>

  return (
    <div className="space-y-6 max-w-6xl">
      <h1 className="text-xl font-semibold">Dashboard</h1>

      {/* VM Summary */}
      <section>
        <h2 className="text-sm font-medium text-muted-foreground uppercase tracking-wide mb-3">Virtual Machines</h2>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          <KpiCard label="Total VMs" value={data.vms.total} accent="blue" />
          <KpiCard label="Powered On" value={data.vms.powered_on} accent="green" />
          <KpiCard label="Powered Off" value={data.vms.powered_off} accent="red" />
          <KpiCard label="Suspended" value={data.vms.suspended} accent="orange" />
        </div>
      </section>

      {/* Infrastructure */}
      <section>
        <h2 className="text-sm font-medium text-muted-foreground uppercase tracking-wide mb-3">Infrastructure</h2>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          <KpiCard label="Hosts" value={data.infrastructure.host_count} accent="purple" />
          <KpiCard label="Clusters" value={data.infrastructure.cluster_count} accent="blue" />
          <KpiCard label="Avg CPU Usage" value={`${data.infrastructure.avg_cpu_usage_pct}%`} accent="orange" />
          <KpiCard label="Avg Memory Usage" value={`${data.infrastructure.avg_memory_usage_pct}%`} accent="orange" />
        </div>
      </section>

      {/* Storage + Alerts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">Datastore Utilization</CardTitle>
          </CardHeader>
          <CardContent>
            <StorageBar datastores={data.storage.datastores} />
          </CardContent>
        </Card>
        <AlertsCard alerts={data.alerts} />
      </div>

      {/* OS Breakdown */}
      {data.vms.by_os.length > 0 && (
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">OS Breakdown</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-1">
              {data.vms.by_os.slice(0, 8).map(({ os, count }) => (
                <div key={os} className="flex justify-between text-sm">
                  <span className="text-muted-foreground truncate max-w-[80%]">{os || 'Unknown'}</span>
                  <span className="font-medium">{count}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
