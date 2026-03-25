import { useState, useEffect } from 'react'
import { Routes, Route } from 'react-router-dom'
import { AppShell } from '@/components/layout/AppShell'
import { DashboardPage } from '@/pages/DashboardPage'
import { TabPage } from '@/pages/TabPage'

export default function App() {
  const [isDark, setIsDark] = useState(
    () => window.matchMedia('(prefers-color-scheme: dark)').matches
  )

  useEffect(() => {
    document.documentElement.classList.toggle('dark', isDark)
  }, [isDark])

  return (
    <Routes>
      <Route element={<AppShell onThemeToggle={() => setIsDark((d) => !d)} isDark={isDark} />}>
        <Route index element={<DashboardPage />} />
        <Route path="/tab/:tabName" element={<TabPage />} />
      </Route>
    </Routes>
  )
}
