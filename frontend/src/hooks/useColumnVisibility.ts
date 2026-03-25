import { useState, useEffect } from 'react'

const STORAGE_KEY = (tabName: string) => `rvtools_columns_${tabName}`

function loadVisible(tabName: string, allColumns: string[], defaultVisible: string[]): Set<string> {
  const stored = localStorage.getItem(STORAGE_KEY(tabName))
  if (stored) {
    try {
      const parsed: string[] = JSON.parse(stored)
      const available = new Set(allColumns)
      const valid = parsed.filter((c) => available.has(c))
      if (valid.length > 0) return new Set(valid)
    } catch {}
  }
  const defaults = defaultVisible.length > 0 ? defaultVisible : allColumns.slice(0, 10)
  return new Set(defaults)
}

/**
 * Manages per-tab column visibility state, persisted in localStorage.
 * On load, intersects stored columns with available columns (drops stale names).
 */
export function useColumnVisibility(
  tabName: string,
  allColumns: string[],
  defaultVisible: string[],
) {
  const [prevTab, setPrevTab] = useState(tabName)
  const [prevColumnsLen, setPrevColumnsLen] = useState(allColumns.length)
  const [visible, setVisible] = useState<Set<string>>(() =>
    loadVisible(tabName, allColumns, defaultVisible),
  )

  // Derived state: re-initialize when tabName changes (React Router reuses component),
  // or when columns first load (allColumns was [] on first render, now has data).
  if (prevTab !== tabName) {
    setPrevTab(tabName)
    setPrevColumnsLen(allColumns.length)
    setVisible(loadVisible(tabName, allColumns, defaultVisible))
  } else if (prevColumnsLen === 0 && allColumns.length > 0) {
    setPrevColumnsLen(allColumns.length)
    setVisible(loadVisible(tabName, allColumns, defaultVisible))
  }

  // Persist whenever visibility changes
  useEffect(() => {
    localStorage.setItem(STORAGE_KEY(tabName), JSON.stringify([...visible]))
  }, [tabName, visible])

  function toggle(column: string) {
    setVisible((prev) => {
      const next = new Set(prev)
      if (next.has(column)) next.delete(column)
      else next.add(column)
      return next
    })
  }

  function reset() {
    const defaults = new Set(
      defaultVisible.length > 0 ? defaultVisible : allColumns.slice(0, 10)
    )
    setVisible(defaults)
    localStorage.removeItem(STORAGE_KEY(tabName))
  }

  return { visible, toggle, reset }
}
