# Fixtures (sample_vinfo, sample_vhost, sample_vdatastore, sample_vsnapshot)
# are provided by backend/tests/conftest.py — no import needed.
import pytest
from datetime import datetime, timedelta
import pandas as pd
from services.dashboard_aggregator import aggregate_dashboard


def make_store(vinfo=None, vhost=None, vdatastore=None, vsnapshot=None, vhealth=None):
    store = {}
    if vinfo is not None:
        store["vinfo"] = vinfo
    if vhost is not None:
        store["vhost"] = vhost
    if vdatastore is not None:
        store["vdatastore"] = vdatastore
    if vsnapshot is not None:
        store["vsnapshot"] = vsnapshot
    if vhealth is not None:
        store["vhealth"] = vhealth
    return store


def test_vm_counts(sample_vinfo):
    result = aggregate_dashboard(make_store(vinfo=sample_vinfo))
    assert result["vms"]["total"] == 2
    assert result["vms"]["powered_on"] == 1
    assert result["vms"]["powered_off"] == 1
    assert result["vms"]["suspended"] == 0


def test_vm_by_os(sample_vinfo):
    result = aggregate_dashboard(make_store(vinfo=sample_vinfo))
    os_names = [x["os"] for x in result["vms"]["by_os"]]
    assert any("Red Hat" in o for o in os_names)


def test_vm_by_cluster(sample_vinfo):
    result = aggregate_dashboard(make_store(vinfo=sample_vinfo))
    clusters = [x["cluster"] for x in result["vms"]["by_cluster"]]
    assert "vSAN Cluster" in clusters


def test_infrastructure_counts(sample_vhost):
    result = aggregate_dashboard(make_store(vhost=sample_vhost))
    assert result["infrastructure"]["host_count"] == 1
    assert result["infrastructure"]["cluster_count"] == 1
    assert result["infrastructure"]["avg_cpu_usage_pct"] == pytest.approx(7.0)


def test_storage_summary(sample_vdatastore):
    result = aggregate_dashboard(make_store(vdatastore=sample_vdatastore))
    assert result["storage"]["datastore_count"] == 1
    assert result["storage"]["total_capacity_mib"] == 5000000
    assert result["storage"]["total_free_mib"] == 2000000
    ds = result["storage"]["datastores"][0]
    assert ds["free_pct"] == pytest.approx(40.0)


def test_snapshot_alerts(sample_vsnapshot):
    result = aggregate_dashboard(make_store(vsnapshot=sample_vsnapshot))
    # snap-old (30 days ago) is old, snap-new (2099-01-01) is not
    assert result["alerts"]["old_snapshots"] == 1


def test_empty_store_returns_zeros():
    result = aggregate_dashboard({})
    assert result["vms"]["total"] == 0
    assert result["infrastructure"]["host_count"] == 0
    assert result["storage"]["datastore_count"] == 0
    assert result["alerts"]["old_snapshots"] == 0
