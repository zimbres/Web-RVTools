import { NavLink } from 'react-router-dom'
import { cn, tabDisplayName } from '@/lib/utils'
import { useTabs } from '@/api/client'

const SIDEBAR_GROUPS: Array<{ label: string; tabs: string[] }> = [
  {
    label: 'Virtual Machines',
    tabs: ['vinfo', 'vcpu', 'vmemory', 'vdisk', 'vpartition', 'vnetwork', 'vcd', 'vusb', 'vsnapshot', 'vtools', 'vsource'],
  },
  {
    label: 'Infrastructure',
    tabs: ['vcluster', 'vrp', 'vhost', 'vhba', 'vnic', 'vlicense'],
  },
  {
    label: 'Storage',
    tabs: ['vdatastore', 'vmultipath', 'vfileinfo'],
  },
  {
    label: 'Networking',
    tabs: ['vswitch', 'vport', 'dvswitch', 'dvport', 'vsc_vmk'],
  },
  {
    label: 'Health',
    tabs: ['vhealth'],
  },
]

export function Sidebar() {
  const { data } = useTabs()
  const available = new Set(data?.tabs ?? [])

  return (
    <aside className="w-56 shrink-0 border-r bg-sidebar overflow-y-auto">
      <nav className="p-2 space-y-4">
        <NavLink
          to="/"
          end
          className={({ isActive }) =>
            cn('flex items-center gap-2 px-3 py-2 rounded-md text-sm font-medium transition-colors',
              isActive ? 'bg-sidebar-accent text-sidebar-accent-foreground' : 'text-sidebar-foreground hover:bg-sidebar-accent/50')
          }
        >
          Dashboard
        </NavLink>

        {SIDEBAR_GROUPS.map((group) => {
          const groupTabs = group.tabs.filter((t) => available.has(t))
          if (available.size > 0 && groupTabs.length === 0) return null
          return (
            <div key={group.label}>
              <p className="px-3 py-1 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                {group.label}
              </p>
              <div className="space-y-0.5">
                {group.tabs.map((tab) => (
                  <NavLink
                    key={tab}
                    to={`/tab/${tab}`}
                    className={({ isActive }) =>
                      cn('block px-4 py-1.5 rounded-md text-sm transition-colors',
                        isActive
                          ? 'bg-sidebar-accent text-sidebar-accent-foreground font-medium'
                          : 'text-sidebar-foreground hover:bg-sidebar-accent/50',
                        !available.has(tab) && 'opacity-40 pointer-events-none')
                    }
                  >
                    {tabDisplayName(tab)}
                  </NavLink>
                ))}
              </div>
            </div>
          )
        })}
      </nav>
    </aside>
  )
}
