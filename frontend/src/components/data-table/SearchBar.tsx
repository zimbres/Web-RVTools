import { useEffect, useState } from 'react'

interface ActiveFilter {
  col: string
  val: string
}

interface Props {
  search: string
  onSearchChange: (v: string) => void
  activeFilter?: ActiveFilter
  onClearFilter: () => void
}

export function SearchBar({ search, onSearchChange, activeFilter, onClearFilter }: Props) {
  const [draft, setDraft] = useState(search)

  useEffect(() => {
    const id = setTimeout(() => onSearchChange(draft), 300)
    return () => clearTimeout(id)
  }, [draft])

  return (
    <div className="flex items-center gap-2">
      <input
        className="border rounded-md px-3 py-1.5 text-sm bg-background flex-1 max-w-sm"
        placeholder="Search all columns…"
        value={draft}
        onChange={(e) => setDraft(e.target.value)}
      />
      {activeFilter && (
        <div className="flex items-center gap-1 bg-primary/10 text-primary text-xs px-2 py-1 rounded-full">
          <span>{activeFilter.col}: {activeFilter.val}</span>
          <button onClick={onClearFilter} className="ml-1 hover:text-primary/70">✕</button>
        </div>
      )}
    </div>
  )
}
