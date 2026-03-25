import { Button, buttonVariants } from '@/components/ui/button'
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover'
import { Checkbox } from '@/components/ui/checkbox'

interface Props {
  allColumns: string[]
  visible: Set<string>
  onToggle: (col: string) => void
  onReset: () => void
}

export function ColumnToggle({ allColumns, visible, onToggle, onReset }: Props) {
  return (
    <Popover>
      <PopoverTrigger className={buttonVariants({ size: 'sm', variant: 'outline' })}>
        Columns
      </PopoverTrigger>
      <PopoverContent className="w-64 max-h-96 overflow-y-auto">
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-medium">Visible columns</span>
          <Button size="sm" variant="ghost" onClick={onReset}>Reset</Button>
        </div>
        <div className="space-y-1">
          {allColumns.map((col) => (
            <label key={col} className="flex items-center gap-2 cursor-pointer hover:bg-muted px-2 py-1 rounded text-sm">
              <Checkbox checked={visible.has(col)} onCheckedChange={() => onToggle(col)} />
              <span className="truncate">{col}</span>
            </label>
          ))}
        </div>
      </PopoverContent>
    </Popover>
  )
}
