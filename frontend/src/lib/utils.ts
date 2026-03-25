import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatMib(mib: number): string {
  if (mib >= 1024 * 1024) return `${(mib / 1024 / 1024).toFixed(1)} TiB`
  if (mib >= 1024) return `${(mib / 1024).toFixed(1)} GiB`
  return `${mib} MiB`
}

export function tabDisplayName(tabName: string): string {
  const map: Record<string, string> = {
    vinfo:      'Info',
    vcpu:       'CPU',
    vmemory:    'Memory',
    vdisk:      'Disk',
    vpartition: 'Partition',
    vnetwork:   'Network',
    vcd:        'CD / DVD',
    vusb:       'USB',
    vsnapshot:  'Snapshots',
    vtools:     'Tools',
    vsource:    'Source',
    vcluster:   'Cluster',
    vrp:        'Resource Pools',
    vhost:      'Host',
    vhba:       'HBA',
    vnic:       'NIC',
    vlicense:   'License',
    vdatastore: 'Datastore',
    vmultipath: 'Multipath',
    vfileinfo:  'File Info',
    vswitch:    'Switch',
    vport:      'Port Groups',
    dvswitch:   'DV Switch',
    dvport:     'DV Port Groups',
    vsc_vmk:    'VMkernel',
    vhealth:    'Health',
  }
  return map[tabName] ?? tabName
}
