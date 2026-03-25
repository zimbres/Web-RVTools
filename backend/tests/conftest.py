import pandas as pd
import pytest
from fastapi.testclient import TestClient
from main import app
from services import store


@pytest.fixture(autouse=True)
def clear_store():
    """Reset global store before each test."""
    store._store.clear()
    store._source = "none"
    store._last_refreshed = None
    yield
    store._store.clear()
    store._source = "none"
    store._last_refreshed = None


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def sample_vinfo() -> pd.DataFrame:
    return pd.DataFrame([
        {"VM": "vm-a", "Powerstate": "poweredOn", "CPUs": 2, "Memory": 4096,
         "Cluster": "vSAN Cluster", "Host": "esx1.example.com",
         "OS according to the VMware Tools": "Red Hat Enterprise Linux 8 (64-bit)"},
        {"VM": "vm-b", "Powerstate": "poweredOff", "CPUs": 4, "Memory": 8192,
         "Cluster": "vSAN Cluster", "Host": "esx2.example.com",
         "OS according to the VMware Tools": "Debian GNU/Linux 11 (64-bit)"},
    ])


@pytest.fixture()
def sample_vhost() -> pd.DataFrame:
    return pd.DataFrame([
        {"Host": "esx1.example.com", "Cluster": "vSAN Cluster",
         "CPU usage %": "7", "Memory usage %": "39",
         "# Memory": 130523, "# Cores": 12,
         "CPU Model": "Intel Xeon Silver 4310"},
    ])


@pytest.fixture()
def sample_vdatastore() -> pd.DataFrame:
    return pd.DataFrame([
        {"Name": "vsanDatastore", "Type": "vsan",
         "Capacity MiB": 5000000, "Free MiB": 2000000,
         "# VMs total": 20, "Hosts": "esx1.example.com, esx2.example.com"},
    ])


@pytest.fixture()
def sample_vsnapshot() -> pd.DataFrame:
    return pd.DataFrame([
        {"VM": "vm-a", "Name": "snap-old",
         "Date / time": "2025-01-01 00:00:00"},
        {"VM": "vm-b", "Name": "snap-new",
         "Date / time": "2099-01-01 00:00:00"},
    ])


@pytest.fixture()
def populated_store(sample_vinfo, sample_vhost, sample_vdatastore, sample_vsnapshot):
    store._store["vinfo"] = sample_vinfo
    store._store["vhost"] = sample_vhost
    store._store["vdatastore"] = sample_vdatastore
    store._store["vsnapshot"] = sample_vsnapshot
    store._source = "csv"
    return store._store
