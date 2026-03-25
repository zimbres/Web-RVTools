import { useRef, useState } from 'react'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { useSource, useUploadFiles, useDisconnectVCenter, useDeleteUpload } from '@/api/client'
import { VCenterDialog } from './VCenterDialog'

interface Props {
  onThemeToggle: () => void
  isDark: boolean
}

export function Topbar({ onThemeToggle, isDark }: Props) {
  const { data: source } = useSource()
  const upload = useUploadFiles()
  const disconnect = useDisconnectVCenter()
  const clearUpload = useDeleteUpload()
  const fileRef = useRef<HTMLInputElement>(null)
  const [vcenterOpen, setVCenterOpen] = useState(false)

  function handleFiles(e: React.ChangeEvent<HTMLInputElement>) {
    if (e.target.files?.length) upload.mutate(e.target.files)
    e.target.value = ''
  }

  return (
    <header className="h-12 border-b flex items-center gap-3 px-4 shrink-0 bg-background">
      <span className="font-semibold text-sm mr-2">⚙ Web RVTools</span>

      <input ref={fileRef} type="file" multiple accept=".csv,.zip" className="hidden" onChange={handleFiles} />
      <Button size="sm" variant="outline" onClick={() => fileRef.current?.click()}
        disabled={upload.isPending}>
        {upload.isPending ? 'Uploading…' : 'Upload CSV / ZIP'}
      </Button>

      {source?.source === 'vcenter' ? (
        <Button size="sm" variant="outline" onClick={() => disconnect.mutate()}>
          Disconnect vCenter
        </Button>
      ) : (
        <Button size="sm" variant="outline" onClick={() => setVCenterOpen(true)}>
          Connect vCenter
        </Button>
      )}

      {source?.source === 'csv' && (
        <Button size="sm" variant="ghost" onClick={() => clearUpload.mutate()}>
          Clear data
        </Button>
      )}

      {source?.connected && (
        <Badge variant={source.source === 'vcenter' ? 'default' : 'secondary'} className="flex items-center gap-1.5">
          {source.source === 'vcenter' && (
            <span className="relative flex size-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75" />
              <span className="relative inline-flex rounded-full size-2 bg-green-500" />
            </span>
          )}
          {source.source === 'vcenter' ? 'Live' : `CSV · ${source.tab_count} tabs`}
        </Badge>
      )}

      <div className="flex-1" />

      {source?.source === 'vcenter' && source.vcenter_host && (
        <span className="text-xs text-muted-foreground truncate max-w-xs">
          {source.vcenter_host}
        </span>
      )}

      <Button size="sm" variant="ghost" onClick={onThemeToggle}>
        {isDark ? '☀ Light' : '🌙 Dark'}
      </Button>

      <VCenterDialog open={vcenterOpen} onOpenChange={setVCenterOpen} />
    </header>
  )
}
