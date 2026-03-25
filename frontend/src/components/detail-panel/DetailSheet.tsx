import { useNavigate } from 'react-router-dom'
import { Sheet, SheetContent, SheetHeader, SheetTitle } from '@/components/ui/sheet'
import { Badge } from '@/components/ui/badge'
import { findLink } from '@/lib/cross-tab-links'
import { CellValue } from '@/components/data-table/CellValue'

interface Props {
  tabName: string
  row: Record<string, string> | null
  onClose: () => void
}

export function DetailSheet({ tabName, row, onClose }: Props) {
  const navigate = useNavigate()

  function handleChipClick(col: string, val: string) {
    const link = findLink(tabName, col)
    if (!link || !val) return
    const params = new URLSearchParams({ col: link.targetColumn, val })
    navigate(`/tab/${link.targetTab}?${params}`)
    onClose()
  }

  return (
    <Sheet open={!!row} onOpenChange={(open: boolean) => !open && onClose()}>
      <SheetContent className="w-[420px] sm:w-[540px] overflow-y-auto">
        <SheetHeader>
          <SheetTitle className="text-base">{row?.['VM'] ?? row?.['Host'] ?? row?.['Name'] ?? 'Details'}</SheetTitle>
        </SheetHeader>
        {row && (
          <div className="mt-4 space-y-3 px-4 pb-6">
            {Object.entries(row).map(([col, val]) => {
              if (!val) return null
              const link = findLink(tabName, col)
              return (
                <div key={col} className="flex gap-3 items-start">
                  <span className="text-xs text-muted-foreground w-40 shrink-0 pt-0.5">{col}</span>
                  {link && val ? (
                    <Badge
                      variant="outline"
                      className="cursor-pointer hover:bg-primary/10 text-xs font-normal truncate max-w-[260px]"
                      onClick={() => handleChipClick(col, val)}
                      title={val}
                    >
                      {val}
                    </Badge>
                  ) : (
                    <CellValue col={col} val={val} />
                  )}
                </div>
              )
            })}
          </div>
        )}
      </SheetContent>
    </Sheet>
  )
}
