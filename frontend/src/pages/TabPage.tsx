import { useTabColumns, useTabData } from '@/api/client'
import { ColumnToggle } from '@/components/data-table/ColumnToggle'
import { DataTable } from '@/components/data-table/DataTable'
import { QuickFilter, POWERSTATE_FILTER, MAINTENANCE_FILTER, HEALTH_FILTER } from '@/components/data-table/QuickFilter'
import type { QuickFilterOption } from '@/components/data-table/QuickFilter'
import { SearchBar } from '@/components/data-table/SearchBar'
import { DetailSheet } from '@/components/detail-panel/DetailSheet'
import { Button } from '@/components/ui/button'
import { useColumnVisibility } from '@/hooks/useColumnVisibility'
import { tabDisplayName } from '@/lib/utils'
import { useEffect, useState } from 'react'
import { useParams, useSearchParams } from 'react-router-dom'

const PAGE_SIZE = 100

const TAB_DEFAULTS: Record<string, string[]> = {
  vinfo: ['VM', 'Powerstate', 'CPUs', 'Memory', 'Primary IP Address', 'Cluster', 'Host', 'OS according to the VMware Tools'],
  vhost: ['Host', 'Cluster', 'CPU Model', '# Cores', 'CPU usage %', '# Memory', 'Memory usage %', 'ESX Version'],
  vdatastore: ['Name', 'Type', 'Capacity MiB', 'Free MiB', 'Free %', '# VMs total', 'Hosts'],
  vhealth: ['Name', 'Message', 'Message type'],
}

// Quick-filter definitions per tab: { col, options }
const TAB_QUICK_FILTERS: Record<string, { col: string; options: QuickFilterOption[] }> = {
  vinfo:     { col: 'Powerstate',       options: POWERSTATE_FILTER   },
  vcpu:      { col: 'Powerstate',       options: POWERSTATE_FILTER   },
  vmemory:   { col: 'Powerstate',       options: POWERSTATE_FILTER   },
  vdisk:     { col: 'Powerstate',       options: POWERSTATE_FILTER   },
  vnetwork:  { col: 'Powerstate',       options: POWERSTATE_FILTER   },
  vsnapshot: { col: 'Powerstate',       options: POWERSTATE_FILTER   },
  vtools:    { col: 'Powerstate',       options: POWERSTATE_FILTER   },
  vhost:     { col: 'Maintenance mode', options: MAINTENANCE_FILTER  },
  vhealth:   { col: 'Message type',     options: HEALTH_FILTER       },
}

export function TabPage() {
  const { tabName = '' } = useParams()
  const [searchParams, setSearchParams] = useSearchParams()

  // Cross-tab filter from URL
  const urlCol = searchParams.get('col') ?? ''
  const urlVal = searchParams.get('val') ?? ''

  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const [selectedRow, setSelectedRow] = useState<Record<string, string> | null>(null)

  // Reset page and search when tab changes
  useEffect(() => {
    setSearch('')
    setPage(1)
    setSelectedRow(null)
  }, [tabName])

  const { data: colData } = useTabColumns(tabName, !!tabName)
  const allColumns = colData?.columns.map((c) => c.name) ?? []
  const defaults = TAB_DEFAULTS[tabName] ?? []
  const { visible, toggle, reset } = useColumnVisibility(tabName, allColumns, defaults)

  const { data, isLoading } = useTabData(
    tabName,
    { search, col: urlCol, val: urlVal, page, size: PAGE_SIZE },
    !!tabName,
  )

  const total = data?.total ?? 0
  const rows = data?.rows ?? []
  const totalPages = Math.ceil(total / PAGE_SIZE)

  const quickFilter = TAB_QUICK_FILTERS[tabName]

  function clearFilter() {
    setSearchParams({})
    setPage(1)
  }

  function applyQuickFilter(col: string, value: string) {
    if (value === '') {
      setSearchParams({})
    } else {
      setSearchParams({ col, val: value })
    }
    setPage(1)
  }

  return (
    <div className="space-y-3 h-full flex flex-col">
      <div className="flex items-center justify-between gap-2 shrink-0">
        <h1 className="text-lg font-semibold">{tabDisplayName(tabName)}</h1>
        <div className="text-xs text-muted-foreground">
          {total.toLocaleString()} rows
        </div>
      </div>

      <div className="flex items-center gap-2 shrink-0 flex-wrap">
        <SearchBar
          search={search}
          onSearchChange={(v) => { setSearch(v); setPage(1) }}
          activeFilter={urlCol && urlVal && urlCol !== quickFilter?.col ? { col: urlCol, val: urlVal } : undefined}
          onClearFilter={clearFilter}
        />
        {quickFilter && (
          <QuickFilter
            options={quickFilter.options}
            active={urlCol === quickFilter.col ? urlVal : ''}
            onChange={(val) => applyQuickFilter(quickFilter.col, val)}
          />
        )}
        <ColumnToggle
          allColumns={allColumns}
          visible={visible}
          onToggle={toggle}
          onReset={reset}
        />
      </div>

      <div className="flex-1 overflow-auto">
        {isLoading ? (
          <p className="text-muted-foreground text-sm">Loading…</p>
        ) : (
          <DataTable
            columns={allColumns}
            visibleColumns={visible}
            rows={rows}
            onRowClick={setSelectedRow}
          />
        )}
      </div>

      {totalPages > 1 && (
        <div className="flex items-center gap-2 shrink-0 justify-end">
          <Button size="sm" variant="outline" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
            ← Prev
          </Button>
          <span className="text-sm text-muted-foreground">
            Page {page} of {totalPages}
          </span>
          <Button size="sm" variant="outline" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>
            Next →
          </Button>
        </div>
      )}

      <DetailSheet
        tabName={tabName}
        row={selectedRow}
        onClose={() => setSelectedRow(null)}
      />
    </div>
  )
}
