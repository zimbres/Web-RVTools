from datetime import datetime, timezone, timedelta
import pandas as pd

SNAPSHOT_AGE_DAYS = 7
SNAPSHOT_DATE_COLUMN = "Date / time"
OS_COLUMN = "OS according to the VMware Tools"


def _safe_float(val) -> float:
    try:
        return float(str(val).replace(",", ".").replace("%", "").strip())
    except (ValueError, TypeError):
        return 0.0


def _safe_int(val) -> int:
    try:
        return int(float(str(val).replace(",", ".")))
    except (ValueError, TypeError):
        return 0


def aggregate_dashboard(store: dict[str, pd.DataFrame]) -> dict:
    return {
        "vms": _aggregate_vms(store.get("vinfo")),
        "infrastructure": _aggregate_infra(store.get("vhost")),
        "storage": _aggregate_storage(store.get("vdatastore")),
        "alerts": _aggregate_alerts(
            store.get("vsnapshot"),
            store.get("vinfo"),
            store.get("vhealth"),
        ),
    }


def _aggregate_vms(df: pd.DataFrame | None) -> dict:
    if df is None or df.empty:
        return {
            "total": 0, "powered_on": 0, "powered_off": 0, "suspended": 0,
            "by_os": [], "by_cluster": [],
        }
    total = len(df)
    powered_on = int((df.get("Powerstate", pd.Series()) == "poweredOn").sum())
    powered_off = int((df.get("Powerstate", pd.Series()) == "poweredOff").sum())
    suspended = int((df.get("Powerstate", pd.Series()) == "suspended").sum())

    by_os: list[dict] = []
    if OS_COLUMN in df.columns:
        counts = df[OS_COLUMN].value_counts().head(10)
        by_os = [{"os": k, "count": int(v)} for k, v in counts.items() if k]

    by_cluster: list[dict] = []
    if "Cluster" in df.columns:
        counts = df["Cluster"].value_counts()
        by_cluster = [{"cluster": k, "count": int(v)} for k, v in counts.items() if k]

    return {
        "total": total,
        "powered_on": powered_on,
        "powered_off": powered_off,
        "suspended": suspended,
        "by_os": by_os,
        "by_cluster": by_cluster,
    }


def _aggregate_infra(df: pd.DataFrame | None) -> dict:
    if df is None or df.empty:
        return {"host_count": 0, "cluster_count": 0,
                "avg_cpu_usage_pct": 0.0, "avg_memory_usage_pct": 0.0}
    host_count = len(df)
    cluster_count = int(df["Cluster"].nunique()) if "Cluster" in df.columns else 0
    avg_cpu = 0.0
    avg_mem = 0.0
    if "CPU usage %" in df.columns:
        avg_cpu = df["CPU usage %"].apply(_safe_float).mean()
    if "Memory usage %" in df.columns:
        avg_mem = df["Memory usage %"].apply(_safe_float).mean()
    return {
        "host_count": host_count,
        "cluster_count": cluster_count,
        "avg_cpu_usage_pct": round(avg_cpu, 1),
        "avg_memory_usage_pct": round(avg_mem, 1),
    }


def _aggregate_storage(df: pd.DataFrame | None) -> dict:
    if df is None or df.empty:
        return {"datastore_count": 0, "total_capacity_mib": 0,
                "total_free_mib": 0, "datastores": []}
    datastore_count = len(df)
    cap_col = "Capacity MiB"
    free_col = "Free MiB"
    total_cap = int(df[cap_col].apply(_safe_int).sum()) if cap_col in df.columns else 0
    total_free = int(df[free_col].apply(_safe_int).sum()) if free_col in df.columns else 0

    datastores = []
    for _, row in df.iterrows():
        cap = _safe_int(row.get(cap_col, 0))
        free = _safe_int(row.get(free_col, 0))
        free_pct = round((free / cap * 100) if cap > 0 else 0.0, 1)
        datastores.append({
            "name": str(row.get("Name", "")),
            "capacity_mib": cap,
            "free_mib": free,
            "free_pct": free_pct,
        })

    return {
        "datastore_count": datastore_count,
        "total_capacity_mib": total_cap,
        "total_free_mib": total_free,
        "datastores": datastores,
    }


def _aggregate_alerts(
    snapshots: pd.DataFrame | None,
    vinfo: pd.DataFrame | None,
    vhealth: pd.DataFrame | None,
) -> dict:
    old_snapshots = 0
    if snapshots is not None and SNAPSHOT_DATE_COLUMN in snapshots.columns:
        cutoff = datetime.now(timezone.utc) - timedelta(days=SNAPSHOT_AGE_DAYS)
        for val in snapshots[SNAPSHOT_DATE_COLUMN]:
            try:
                dt = pd.to_datetime(val, utc=True)
                if dt < cutoff:
                    old_snapshots += 1
            except Exception:
                pass

    powered_off_vms = 0
    if vinfo is not None and "Powerstate" in vinfo.columns:
        powered_off_vms = int((vinfo["Powerstate"] == "poweredOff").sum())

    health_issues = 0
    if vhealth is not None and "Overall status" in vhealth.columns:
        health_issues = int((vhealth["Overall status"] != "green").sum())

    return {
        "old_snapshots": old_snapshots,
        "powered_off_vms": powered_off_vms,
        "health_issues": health_issues,
    }
