import { Outlet } from 'react-router-dom'
import { Sidebar } from './Sidebar'
import { Topbar } from './Topbar'

interface Props {
  onThemeToggle: () => void
  isDark: boolean
}

export function AppShell({ onThemeToggle, isDark }: Props) {
  return (
    <div className="flex flex-col h-screen overflow-hidden">
      <Topbar onThemeToggle={onThemeToggle} isDark={isDark} />
      <div className="flex flex-1 overflow-hidden">
        <Sidebar />
        <main className="flex-1 overflow-auto p-4">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
