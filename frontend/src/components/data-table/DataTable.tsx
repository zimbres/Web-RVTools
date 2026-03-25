import { useState } from 'react'
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  flexRender,
  type ColumnDef,
  type SortingState,
} from '@tanstack/react-table'
import { CellValue } from './CellValue'

interface Props {
  columns: string[]
  visibleColumns: Set<string>
  rows: Record<string, string>[]
  onRowClick: (row: Record<string, string>) => void
}

export function DataTable({ columns, visibleColumns, rows, onRowClick }: Props) {
  const [sorting, setSorting] = useState<SortingState>([])
  const visible = columns.filter((c) => visibleColumns.has(c))

  const colDefs: ColumnDef<Record<string, string>>[] = visible.map((col) => ({
    id: col,
    accessorKey: col,
    header: col,
    cell: ({ getValue }) => (
      <CellValue col={col} val={String(getValue() ?? '')} />
    ),
  }))

  const table = useReactTable({
    data: rows,
    columns: colDefs,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  })

  return (
    <div className="overflow-auto rounded-md border">
      <table className="w-full text-sm">
        <thead className="bg-muted/50 sticky top-0">
          {table.getHeaderGroups().map((hg) => (
            <tr key={hg.id}>
              {hg.headers.map((h) => {
                const sorted = h.column.getIsSorted()
                return (
                  <th
                    key={h.id}
                    className="px-3 py-2 text-left font-medium text-muted-foreground whitespace-nowrap border-b cursor-pointer select-none hover:text-foreground"
                    onClick={h.column.getToggleSortingHandler()}
                  >
                    <span className="inline-flex items-center gap-1">
                      {flexRender(h.column.columnDef.header, h.getContext())}
                      <span className="text-xs">
                        {sorted === 'asc' ? '↑' : sorted === 'desc' ? '↓' : <span className="opacity-30">↕</span>}
                      </span>
                    </span>
                  </th>
                )
              })}
            </tr>
          ))}
        </thead>
        <tbody>
          {table.getRowModel().rows.map((row) => (
            <tr
              key={row.id}
              className="border-b hover:bg-muted/30 cursor-pointer transition-colors"
              onClick={() => onRowClick(row.original)}
            >
              {row.getVisibleCells().map((cell) => (
                <td key={cell.id} className="px-3 py-1.5">
                  {flexRender(cell.column.columnDef.cell, cell.getContext())}
                </td>
              ))}
            </tr>
          ))}
          {rows.length === 0 && (
            <tr>
              <td colSpan={Math.max(visible.length, 1)} className="text-center py-8 text-muted-foreground">
                No results
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  )
}
