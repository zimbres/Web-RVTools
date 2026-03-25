from typing import Literal
from pydantic import BaseModel


class SourceResponse(BaseModel):
    source: Literal["none", "csv", "vcenter"]
    connected: bool
    tab_count: int
    tabs: list[str]
    last_refreshed: str | None  # ISO 8601 or None
    vcenter_host: str | None = None


class UploadResponse(BaseModel):
    source: Literal["csv"]
    tabs: list[str]
    tab_count: int


class ColumnMeta(BaseModel):
    name: str
    type: Literal["string", "number", "boolean", "date"]


class ColumnsResponse(BaseModel):
    columns: list[ColumnMeta]


class TabResponse(BaseModel):
    total: int
    page: int
    size: int
    rows: list[dict]


class TabsResponse(BaseModel):
    tabs: list[str]


class VmSummary(BaseModel):
    total: int
    powered_on: int
    powered_off: int
    suspended: int
    by_os: list[dict]
    by_cluster: list[dict]


class InfrastructureSummary(BaseModel):
    host_count: int
    cluster_count: int
    avg_cpu_usage_pct: float
    avg_memory_usage_pct: float


class DatastoreItem(BaseModel):
    name: str
    capacity_mib: int
    free_mib: int
    free_pct: float


class StorageSummary(BaseModel):
    datastore_count: int
    total_capacity_mib: int
    total_free_mib: int
    datastores: list[DatastoreItem]


class AlertsSummary(BaseModel):
    old_snapshots: int
    powered_off_vms: int
    health_issues: int


class DashboardResponse(BaseModel):
    vms: VmSummary
    infrastructure: InfrastructureSummary
    storage: StorageSummary
    alerts: AlertsSummary
