import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import type {
  SourceResponse, DashboardResponse, TabsResponse,
  ColumnsResponse, TabResponse, UploadResponse,
} from '@/types/api'

const BASE = '/api'

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`)
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

// --- Queries ---

export function useSource() {
  return useQuery<SourceResponse>({
    queryKey: ['source'],
    queryFn: () => get('/source'),
    refetchInterval: 5000,
  })
}

export function useDashboard(enabled: boolean) {
  return useQuery<DashboardResponse>({
    queryKey: ['dashboard'],
    queryFn: () => get('/dashboard'),
    enabled,
    refetchInterval: 30_000,
  })
}

export function useTabs() {
  return useQuery<TabsResponse>({
    queryKey: ['tabs'],
    queryFn: () => get('/tabs'),
  })
}

export function useTabColumns(tabName: string, enabled: boolean) {
  return useQuery<ColumnsResponse>({
    queryKey: ['tab-columns', tabName],
    queryFn: () => get(`/tab/${tabName}/columns`),
    enabled,
  })
}

export function useTabData(
  tabName: string,
  params: { search?: string; col?: string; val?: string; page: number; size: number },
  enabled: boolean,
) {
  const query = new URLSearchParams()
  if (params.search) query.set('search', params.search)
  if (params.col) query.set('col', params.col)
  if (params.val) query.set('val', params.val)
  query.set('page', String(params.page))
  query.set('size', String(params.size))

  return useQuery<TabResponse>({
    queryKey: ['tab-data', tabName, params],
    queryFn: () => get(`/tab/${tabName}?${query}`),
    enabled,
    refetchInterval: 30_000,
  })
}

// --- Mutations ---

export function useUploadFiles() {
  const qc = useQueryClient()
  return useMutation<UploadResponse, Error, FileList>({
    mutationFn: async (files) => {
      const form = new FormData()
      Array.from(files).forEach((f) => form.append('files', f))
      const res = await fetch(`${BASE}/upload`, { method: 'POST', body: form })
      if (!res.ok) throw new Error(await res.text())
      return res.json()
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['source'] })
      qc.invalidateQueries({ queryKey: ['tabs'] })
      qc.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })
}

export function useConnectVCenter() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (body: {
      host: string; username: string; password: string; ignore_ssl: boolean
    }) => {
      const res = await fetch(`${BASE}/vcenter/connect`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      })
      if (!res.ok) {
        const body = await res.json().catch(() => null)
        throw new Error(body?.detail ?? 'Connection failed.')
      }
      return res.json()
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['source'] })
      qc.invalidateQueries({ queryKey: ['tabs'] })
      qc.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })
}

export function useDisconnectVCenter() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      const res = await fetch(`${BASE}/vcenter/disconnect`, { method: 'DELETE' })
      if (!res.ok) throw new Error(await res.text())
      return res.json()
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['source'] })
      qc.invalidateQueries({ queryKey: ['tabs'] })
      qc.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })
}

export function useDeleteUpload() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      const res = await fetch(`${BASE}/upload`, { method: 'DELETE' })
      if (!res.ok) throw new Error(await res.text())
      return res.json()
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['source'] })
      qc.invalidateQueries({ queryKey: ['tabs'] })
      qc.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })
}
