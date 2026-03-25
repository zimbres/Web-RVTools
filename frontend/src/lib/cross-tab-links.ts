export interface CrossTabLink {
  sourceTab: string
  sourceColumn: string
  targetTab: string
  targetColumn: string
  matchMode: 'exact' | 'contains'
}

export const CROSS_TAB_LINKS: CrossTabLink[] = [
  { sourceTab: 'vinfo', sourceColumn: 'Host', targetTab: 'vhost', targetColumn: 'Host', matchMode: 'exact' },
  { sourceTab: 'vinfo', sourceColumn: 'Cluster', targetTab: 'vcluster', targetColumn: 'Name', matchMode: 'exact' },
  { sourceTab: 'vinfo', sourceColumn: 'Resource pool', targetTab: 'vrp', targetColumn: 'Name', matchMode: 'exact' },
  { sourceTab: 'vhost', sourceColumn: 'Cluster', targetTab: 'vcluster', targetColumn: 'Name', matchMode: 'exact' },
  { sourceTab: 'vdisk', sourceColumn: 'VM', targetTab: 'vinfo', targetColumn: 'VM', matchMode: 'exact' },
  { sourceTab: 'vnetwork', sourceColumn: 'VM', targetTab: 'vinfo', targetColumn: 'VM', matchMode: 'exact' },
  { sourceTab: 'vsnapshot', sourceColumn: 'VM', targetTab: 'vinfo', targetColumn: 'VM', matchMode: 'exact' },
  { sourceTab: 'vdatastore', sourceColumn: 'Hosts', targetTab: 'vhost', targetColumn: 'Host', matchMode: 'contains' },
]

export function findLink(sourceTab: string, column: string): CrossTabLink | undefined {
  return CROSS_TAB_LINKS.find(
    (l) => l.sourceTab === sourceTab && l.sourceColumn === column
  )
}
