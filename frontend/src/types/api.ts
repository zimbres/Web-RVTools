export type DataSource = 'none' | 'csv' | 'vcenter'

export interface SourceResponse {
  source: DataSource
  connected: boolean
  tab_count: number
  tabs: string[]
  last_refreshed: string | null
  vcenter_host: string | null
}

export interface UploadResponse {
  source: 'csv'
  tabs: string[]
  tab_count: number
}

export interface ColumnMeta {
  name: string
  type: 'string' | 'number' | 'boolean' | 'date'
}

export interface ColumnsResponse {
  columns: ColumnMeta[]
}

export interface TabResponse {
  total: number
  page: number
  size: number
  rows: Record<string, string>[]
}

export interface TabsResponse {
  tabs: string[]
}

export interface VmSummary {
  total: number
  powered_on: number
  powered_off: number
  suspended: number
  by_os: Array<{ os: string; count: number }>
  by_cluster: Array<{ cluster: string; count: number }>
}

export interface InfrastructureSummary {
  host_count: number
  cluster_count: number
  avg_cpu_usage_pct: number
  avg_memory_usage_pct: number
}

export interface DatastoreItem {
  name: string
  capacity_mib: number
  free_mib: number
  free_pct: number
}

export interface StorageSummary {
  datastore_count: number
  total_capacity_mib: number
  total_free_mib: number
  datastores: DatastoreItem[]
}

export interface AlertsSummary {
  old_snapshots: number
  powered_off_vms: number
  health_issues: number
}

export interface DashboardResponse {
  vms: VmSummary
  infrastructure: InfrastructureSummary
  storage: StorageSummary
  alerts: AlertsSummary
}
