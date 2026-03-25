import { useState } from 'react'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { useConnectVCenter } from '@/api/client'

interface Props {
  open: boolean
  onOpenChange: (open: boolean) => void
}

export function VCenterDialog({ open, onOpenChange }: Props) {
  const [host, setHost] = useState('')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [ignoreSSL, setIgnoreSSL] = useState(false)
  const connect = useConnectVCenter()

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    connect.mutate(
      { host, username, password, ignore_ssl: ignoreSSL },
      { onSuccess: () => onOpenChange(false) }
    )
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Connect to vCenter</DialogTitle>
        </DialogHeader>
        <form onSubmit={handleSubmit} className="space-y-3">
          <input className="w-full border rounded px-3 py-2 text-sm bg-background"
            placeholder="vCenter host" value={host} onChange={(e) => setHost(e.target.value)} required />
          <input className="w-full border rounded px-3 py-2 text-sm bg-background"
            placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} required />
          <input type="password" className="w-full border rounded px-3 py-2 text-sm bg-background"
            placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={ignoreSSL} onChange={(e) => setIgnoreSSL(e.target.checked)} />
            Ignore SSL certificate
          </label>
          {connect.error && (
            <p className="text-destructive text-sm">{connect.error.message}</p>
          )}
          <DialogFooter>
            <Button type="submit" disabled={connect.isPending}>
              {connect.isPending ? 'Connecting…' : 'Connect'}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}
