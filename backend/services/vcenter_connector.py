"""
vCenter connector using pyVmomi.
Populates _store with the same tab names as the CSV parser.
"""
import threading
import time
from datetime import datetime, timezone

import pandas as pd
from pyVim.connect import SmartConnect, Disconnect
from pyVmomi import vim

from services import store


def connect(host: str, username: str, password: str, ignore_ssl: bool = False):
    """Connect to vCenter, populate store, start background refresh."""
    import ssl
    context = None
    if ignore_ssl:
        context = ssl._create_unverified_context()

    si = SmartConnect(
        host=host, user=username, pwd=password,
        sslContext=context,
    )
    # Initial data load
    data = _collect_all(si)
    store.set_store(data, "vcenter")
    store._last_refreshed = datetime.now(timezone.utc).isoformat()

    # Background refresh thread — use the module-level stop event in-place (never replace it)
    store._stop_event.clear()

    def refresh_loop():
        while not store._stop_event.is_set():
            time.sleep(30)
            if store._stop_event.is_set():
                break
            try:
                refreshed = _collect_all(si)
                store._store = refreshed
                store._last_refreshed = datetime.now(timezone.utc).isoformat()
            except Exception:
                pass
        Disconnect(si)

    t = threading.Thread(target=refresh_loop, daemon=True)
    store.set_refresh_thread(t)
    t.start()


def _s(val, default="") -> str:
    """Safely convert a pyVmomi value to string."""
    if val is None:
        return default
    return str(val)


def _safe(fn, *args, tab: str = "?") -> pd.DataFrame:
    """Run a collector function; return an empty DataFrame on any error."""
    try:
        return fn(*args)
    except Exception as exc:
        import logging
        logging.getLogger(__name__).warning("vCenter collector %s failed: %s", tab, exc)
        return pd.DataFrame()


def _collect_all(si) -> dict[str, pd.DataFrame]:
    """Collect all supported tabs from vCenter. Returns store-compatible dict."""
    content = si.RetrieveContent()

    vms = _get_all_vms(content)
    hosts = _get_all_hosts(content)
    clusters = _get_all_clusters(content)
    datastores = _get_all_datastores(content)

    tables: dict[str, pd.DataFrame] = {}
    tables["vinfo"] = _safe(_collect_vinfo, vms, tab="vinfo")
    tables["vcpu"] = _safe(_collect_vcpu, vms, tab="vcpu")
    tables["vmemory"] = _safe(_collect_vmemory, vms, tab="vmemory")
    tables["vdisk"] = _safe(_collect_vdisk, vms, tab="vdisk")
    tables["vnetwork"] = _safe(_collect_vnetwork, vms, tab="vnetwork")
    tables["vsnapshot"] = _safe(_collect_vsnapshots, vms, tab="vsnapshot")
    tables["vtools"] = _safe(_collect_vtools, vms, tab="vtools")
    tables["vcd"] = _safe(_collect_vcd, vms, tab="vcd")
    tables["vpartition"] = _safe(_collect_vpartition, vms, tab="vpartition")
    tables["vusb"] = _safe(_collect_vusb, vms, tab="vusb")
    tables["vsource"] = _safe(_collect_vsource, vms, tab="vsource")
    tables["vhost"] = _safe(_collect_vhost, hosts, tab="vhost")
    tables["vcluster"] = _safe(_collect_vcluster, clusters, tab="vcluster")
    tables["vrp"] = _safe(_collect_vrp, content, tab="vrp")
    tables["vhba"] = _safe(_collect_vhba, hosts, tab="vhba")
    tables["vnic"] = _safe(_collect_vnic, hosts, tab="vnic")
    tables["vdatastore"] = _safe(_collect_vdatastore, datastores, tab="vdatastore")
    tables["vmultipath"] = _safe(_collect_vmultipath, hosts, tab="vmultipath")
    tables["vfileinfo"] = _safe(_collect_vfileinfo, datastores, tab="vfileinfo")
    tables["vswitch"] = _safe(_collect_vswitch, hosts, tab="vswitch")
    tables["vport"] = _safe(_collect_vport, hosts, tab="vport")
    tables["dvswitch"] = _safe(_collect_dvswitch, content, tab="dvswitch")
    tables["dvport"] = _safe(_collect_dvport, content, tab="dvport")
    tables["vsc_vmk"] = _safe(_collect_vsc_vmk, hosts, tab="vsc_vmk")
    tables["vhealth"] = _safe(_collect_vhealth, content, tab="vhealth")
    tables["vlicense"] = _safe(_collect_vlicense, content, tab="vlicense")

    return {k: v for k, v in tables.items() if not v.empty}


# ---------------------------------------------------------------------------
# Object collectors
# ---------------------------------------------------------------------------

def _get_all_vms(content) -> list:
    cv = content.viewManager.CreateContainerView(content.rootFolder, [vim.VirtualMachine], True)
    vms = list(cv.view)
    cv.Destroy()
    return vms


def _get_all_hosts(content) -> list:
    cv = content.viewManager.CreateContainerView(content.rootFolder, [vim.HostSystem], True)
    hosts = list(cv.view)
    cv.Destroy()
    return hosts


def _get_all_clusters(content) -> list:
    cv = content.viewManager.CreateContainerView(content.rootFolder, [vim.ClusterComputeResource], True)
    clusters = list(cv.view)
    cv.Destroy()
    return clusters


def _get_all_datastores(content) -> list:
    cv = content.viewManager.CreateContainerView(content.rootFolder, [vim.Datastore], True)
    ds = list(cv.view)
    cv.Destroy()
    return ds


# ---------------------------------------------------------------------------
# VM tabs
# ---------------------------------------------------------------------------

def _vm_cluster_host(vm) -> tuple[str, str]:
    """Return (cluster_name, host_name) for a VM."""
    host_obj = vm.runtime.host if vm.runtime else None
    host_name = _s(host_obj.name) if host_obj else ""
    cluster_name = ""
    if host_obj and host_obj.parent:
        parent = host_obj.parent
        if isinstance(parent, vim.ClusterComputeResource):
            cluster_name = _s(parent.name)
    return cluster_name, host_name


def _collect_vinfo(vms: list) -> pd.DataFrame:
    rows = []
    for vm in vms:
        cfg = vm.config
        summary = vm.summary
        runtime = vm.runtime
        guest = summary.guest if summary else None
        cluster, host = _vm_cluster_host(vm)
        rows.append({
            "VM": _s(cfg.name) if cfg else "",
            "Powerstate": _s(runtime.powerState) if runtime else "",
            "Template": _s(cfg.template) if cfg else "",
            "Config status": _s(summary.config.vmPathName) if summary else "",
            "DNS Name": _s(guest.hostName) if guest else "",
            "Connection state": _s(runtime.connectionState) if runtime else "",
            "Guest state": _s(vm.guest.guestState) if vm.guest else "",
            "Heartbeat": _s(guest.toolsRunningStatus) if guest else "",
            "Consolidation Needed": _s(runtime.consolidationNeeded) if runtime else "",
            "Config file": _s(cfg.files.vmPathName) if cfg and cfg.files else "",
            "vCenter or standalone": "vCenter",
            "Datacenter": "",
            "Cluster": cluster,
            "Host": host,
            "OS according to the configuration file": _s(cfg.guestFullName) if cfg else "",
            "OS according to the VMware Tools": _s(guest.guestFullName) if guest else "",
            "VM Version": _s(cfg.version) if cfg else "",
            "CPUs": _s(cfg.hardware.numCPU) if cfg and cfg.hardware else "",
            "Memory": _s(cfg.hardware.memoryMB) if cfg and cfg.hardware else "",
            "NICs": _s(len([d for d in cfg.hardware.device if isinstance(d, vim.vm.device.VirtualEthernetCard)])) if cfg and cfg.hardware else "",
            "Disks": _s(len([d for d in cfg.hardware.device if isinstance(d, vim.vm.device.VirtualDisk)])) if cfg and cfg.hardware else "",
            "Primary IP Address": _s(guest.ipAddress) if guest else "",
            "Network #1": "",
            "Num Monitors": "",
            "Annotation": _s(cfg.annotation) if cfg else "",
            "Resource pool": _s(vm.resourcePool.name) if vm.resourcePool else "",
            "UUID": _s(cfg.uuid) if cfg else "",
            "Instance UUID": _s(cfg.instanceUuid) if cfg else "",
            "BIOS UUID": _s(cfg.uuid) if cfg else "",
        })
    return pd.DataFrame(rows).fillna("")


def _collect_vcpu(vms: list) -> pd.DataFrame:
    rows = []
    for vm in vms:
        cfg = vm.config
        if not cfg or not cfg.hardware:
            continue
        alloc = cfg.cpuAllocation
        rows.append({
            "VM": _s(cfg.name),
            "Powerstate": _s(vm.runtime.powerState) if vm.runtime else "",
            "CPUs": _s(cfg.hardware.numCPU),
            "Cores per socket": _s(cfg.hardware.numCoresPerSocket),
            "CPU Reservation": _s(alloc.reservation) if alloc else "",
            "CPU Limit": _s(alloc.limit) if alloc else "",
            "CPU Shares": _s(alloc.shares.shares) if alloc and alloc.shares else "",
            "CPU Shares level": _s(alloc.shares.level) if alloc and alloc.shares else "",
            "HT Active": "",
            "vNUMA Preferred node": "",
            "vNUMA Nodes": "",
        })
    return pd.DataFrame(rows).fillna("")


def _collect_vmemory(vms: list) -> pd.DataFrame:
    rows = []
    for vm in vms:
        cfg = vm.config
        if not cfg or not cfg.hardware:
            continue
        alloc = cfg.memoryAllocation
        summary = vm.summary
        rows.append({
            "VM": _s(cfg.name),
            "Powerstate": _s(vm.runtime.powerState) if vm.runtime else "",
            "Memory": _s(cfg.hardware.memoryMB),
            "Memory Reservation": _s(alloc.reservation) if alloc else "",
            "Memory Limit": _s(alloc.limit) if alloc else "",
            "Memory Shares": _s(alloc.shares.shares) if alloc and alloc.shares else "",
            "Memory Shares level": _s(alloc.shares.level) if alloc and alloc.shares else "",
            "Overhead": _s(summary.runtime.memoryOverhead) if summary and summary.runtime else "",
            "Balloon": _s(summary.quickStats.balloonedMemory) if summary and summary.quickStats else "",
            "Active": _s(summary.quickStats.activeMemory) if summary and summary.quickStats else "",
            "Consumed overhead": "",
            "Swapped": "",
        })
    return pd.DataFrame(rows).fillna("")


def _collect_vdisk(vms: list) -> pd.DataFrame:
    rows = []
    for vm in vms:
        cfg = vm.config
        if not cfg or not cfg.hardware:
            continue
        for dev in cfg.hardware.device:
            if not isinstance(dev, vim.vm.device.VirtualDisk):
                continue
            backing = dev.backing
            rows.append({
                "VM": _s(cfg.name),
                "Powerstate": _s(vm.runtime.powerState) if vm.runtime else "",
                "Disk": _s(dev.deviceInfo.label) if dev.deviceInfo else "",
                "Capacity MiB": _s(dev.capacityInKB // 1024) if dev.capacityInKB else "",
                "Capacity KB": _s(dev.capacityInKB),
                "Disk Mode": _s(backing.diskMode) if hasattr(backing, "diskMode") else "",
                "Eagerly Scrub": _s(backing.eagerlyScrub) if hasattr(backing, "eagerlyScrub") else "",
                "Thin Provisioned": _s(backing.thinProvisioned) if hasattr(backing, "thinProvisioned") else "",
                "Controller": "",
                "Unit": _s(dev.unitNumber),
                "Datastore": _s(backing.datastore.name) if hasattr(backing, "datastore") and backing.datastore else "",
                "Disk Path": _s(backing.fileName) if hasattr(backing, "fileName") else "",
                "Raw": _s(isinstance(backing, vim.vm.device.VirtualDisk.RawDiskMappingVer1BackingInfo)),
            })
    return pd.DataFrame(rows).fillna("")


def _collect_vnetwork(vms: list) -> pd.DataFrame:
    rows = []
    for vm in vms:
        cfg = vm.config
        if not cfg or not cfg.hardware:
            continue
        for dev in cfg.hardware.device:
            if not isinstance(dev, vim.vm.device.VirtualEthernetCard):
                continue
            backing = dev.backing
            network_name = ""
            if isinstance(backing, vim.vm.device.VirtualEthernetCard.NetworkBackingInfo):
                network_name = _s(backing.deviceName)
            elif isinstance(backing, vim.vm.device.VirtualEthernetCard.DistributedVirtualPortBackingInfo):
                if backing.port and backing.port.portgroupKey:
                    network_name = _s(backing.port.portgroupKey)
            rows.append({
                "VM": _s(cfg.name),
                "Powerstate": _s(vm.runtime.powerState) if vm.runtime else "",
                "Network #": _s(dev.deviceInfo.label) if dev.deviceInfo else "",
                "Name": network_name,
                "Adapter": type(dev).__name__.replace("Virtual", ""),
                "MAC Address": _s(dev.macAddress),
                "Wake on LAN": _s(dev.wakeOnLanEnabled) if hasattr(dev, "wakeOnLanEnabled") else "",
                "Connected": _s(dev.connectable.connected) if dev.connectable else "",
                "Start connected": _s(dev.connectable.startConnected) if dev.connectable else "",
                "Direct Path IO": "",
            })
    return pd.DataFrame(rows).fillna("")


def _walk_snapshots(snapshot_list, vm_name: str, powerstate: str, rows: list):
    for snap in snapshot_list:
        rows.append({
            "VM": vm_name,
            "Powerstate": powerstate,
            "Snapshot": _s(snap.name),
            "Description": _s(snap.description),
            "Created": _s(snap.createTime),
            "Size MiB": "",
            "State": _s(snap.state),
            "Quiesced": _s(snap.quiesced),
            "Children": _s(len(snap.childSnapshotList)),
        })
        if snap.childSnapshotList:
            _walk_snapshots(snap.childSnapshotList, vm_name, powerstate, rows)


def _collect_vsnapshots(vms: list) -> pd.DataFrame:
    rows = []
    for vm in vms:
        cfg = vm.config
        if not cfg:
            continue
        if vm.snapshot and vm.snapshot.rootSnapshotList:
            _walk_snapshots(
                vm.snapshot.rootSnapshotList,
                _s(cfg.name),
                _s(vm.runtime.powerState) if vm.runtime else "",
                rows,
            )
    return pd.DataFrame(rows).fillna("")


def _collect_vtools(vms: list) -> pd.DataFrame:
    rows = []
    for vm in vms:
        cfg = vm.config
        if not cfg:
            continue
        summary = vm.summary
        guest = summary.guest if summary else None
        rows.append({
            "VM": _s(cfg.name),
            "Powerstate": _s(vm.runtime.powerState) if vm.runtime else "",
            "DNS Name": _s(guest.hostName) if guest else "",
            "IP Address": _s(guest.ipAddress) if guest else "",
            "Guest state": _s(vm.guest.guestState) if vm.guest else "",
            "Tools status": _s(guest.toolsStatus) if guest else "",
            "Tools version": _s(cfg.tools.toolsVersion) if cfg.tools else "",
            "Tools running status": _s(guest.toolsRunningStatus) if guest else "",
            "Tools version status": _s(getattr(guest, "toolsVersionStatus2", None) or getattr(guest, "toolsVersionStatus", None)) if guest else "",
            "Guest Heartbeat": "",
        })
    return pd.DataFrame(rows).fillna("")


def _collect_vcd(vms: list) -> pd.DataFrame:
    rows = []
    for vm in vms:
        cfg = vm.config
        if not cfg or not cfg.hardware:
            continue
        for dev in cfg.hardware.device:
            if not isinstance(dev, vim.vm.device.VirtualCdrom):
                continue
            backing = dev.backing
            iso = ""
            if isinstance(backing, vim.vm.device.VirtualCdrom.IsoBackingInfo):
                iso = _s(backing.fileName)
            rows.append({
                "VM": _s(cfg.name),
                "Powerstate": _s(vm.runtime.powerState) if vm.runtime else "",
                "CD/DVD": _s(dev.deviceInfo.label) if dev.deviceInfo else "",
                "Connected": _s(dev.connectable.connected) if dev.connectable else "",
                "Start connected": _s(dev.connectable.startConnected) if dev.connectable else "",
                "ISO file": iso,
                "Type": type(backing).__name__ if backing else "",
            })
    return pd.DataFrame(rows).fillna("")


def _collect_vusb(vms: list) -> pd.DataFrame:
    rows = []
    for vm in vms:
        cfg = vm.config
        if not cfg or not cfg.hardware:
            continue
        for dev in cfg.hardware.device:
            if not isinstance(dev, vim.vm.device.VirtualUSB):
                continue
            rows.append({
                "VM": _s(cfg.name),
                "Powerstate": _s(vm.runtime.powerState) if vm.runtime else "",
                "USB": _s(dev.deviceInfo.label) if dev.deviceInfo else "",
                "Connected": _s(dev.connected),
                "Speed": _s(getattr(dev, "speed", "")),
                "Vendor ID": _s(hex(getattr(dev, "vendorId", 0) or 0)),
                "Product ID": _s(hex(getattr(dev, "productId", 0) or 0)),
            })
    return pd.DataFrame(rows).fillna("")


def _collect_vpartition(vms: list) -> pd.DataFrame:
    """Guest disk partitions — only available when VMware Tools are installed and running."""
    rows = []
    for vm in vms:
        cfg = vm.config
        if not cfg:
            continue
        guest = vm.guest
        if not guest or not guest.disk:
            continue
        for disk in guest.disk:
            capacity_mb = (disk.capacity // (1024 * 1024)) if disk.capacity else 0
            free_mb = (disk.freeSpace // (1024 * 1024)) if disk.freeSpace else 0
            rows.append({
                "VM": _s(cfg.name),
                "Powerstate": _s(vm.runtime.powerState) if vm.runtime else "",
                "Disk": _s(disk.diskPath),
                "Capacity MiB": _s(capacity_mb),
                "Free MiB": _s(free_mb),
                "Free %": _s(round(free_mb / capacity_mb * 100, 1)) if capacity_mb else "",
            })
    return pd.DataFrame(rows).fillna("")


def _collect_vsource(vms: list) -> pd.DataFrame:
    rows = []
    for vm in vms:
        cfg = vm.config
        if not cfg:
            continue
        rows.append({
            "VM": _s(cfg.name),
            "vCenter or standalone": "vCenter",
            "UUID": _s(cfg.uuid),
        })
    return pd.DataFrame(rows).fillna("")


# ---------------------------------------------------------------------------
# Infrastructure tabs
# ---------------------------------------------------------------------------

def _collect_vhost(hosts: list) -> pd.DataFrame:
    rows = []
    for host in hosts:
        summary = host.summary
        hw = summary.hardware if summary else None
        config = host.config
        runtime = host.runtime
        cluster_name = ""
        if host.parent and isinstance(host.parent, vim.ClusterComputeResource):
            cluster_name = _s(host.parent.name)
        total_cpu_mhz = (hw.cpuMhz * hw.numCpuCores) if hw else 0
        used_cpu_mhz = summary.quickStats.overallCpuUsage if summary and summary.quickStats else 0
        cpu_pct = round(used_cpu_mhz / total_cpu_mhz * 100, 1) if total_cpu_mhz else ""
        total_mem_mb = (hw.memorySize // (1024 * 1024)) if hw else 0
        used_mem_mb = summary.quickStats.overallMemoryUsage if summary and summary.quickStats else 0
        mem_pct = round(used_mem_mb / total_mem_mb * 100, 1) if total_mem_mb else ""
        rows.append({
            "Host": _s(host.name),
            "Datacenter": "",
            "Cluster": cluster_name,
            "# VMs": _s(len(host.vm)) if host.vm else "0",
            "CPU Model": _s(hw.cpuModel) if hw else "",
            "# CPU": _s(hw.numCpuPkgs) if hw else "",
            "Cores per CPU": _s(hw.numCpuCores // hw.numCpuPkgs) if hw and hw.numCpuPkgs else "",
            "# Cores": _s(hw.numCpuCores) if hw else "",
            "# Logical CPUs": _s(hw.numCpuThreads) if hw else "",
            "CPU Speed MHz": _s(hw.cpuMhz) if hw else "",
            "CPU usage MHz": _s(used_cpu_mhz),
            "CPU usage %": _s(cpu_pct),
            "# Memory": _s(total_mem_mb),
            "Memory usage MB": _s(used_mem_mb),
            "Memory usage %": _s(mem_pct),
            "Powerstate": _s(runtime.powerState) if runtime else "",
            "Connection state": _s(runtime.connectionState) if runtime else "",
            "Maintenance mode": _s(runtime.inMaintenanceMode) if runtime else "",
            "vCenter or standalone": "vCenter",
            "ESX Version": _s(config.product.version) if config and config.product else "",
            "ESX Build": _s(config.product.build) if config and config.product else "",
            "Hyperthreading": _s(config.hyperThread.active) if config and config.hyperThread else "",
            "Model": _s(hw.model) if hw else "",
            "Vendor": _s(hw.vendor) if hw else "",
        })
    return pd.DataFrame(rows).fillna("")


def _collect_vcluster(clusters: list) -> pd.DataFrame:
    rows = []
    for cluster in clusters:
        summary = cluster.summary
        config = cluster.configuration
        rows.append({
            "Name": _s(cluster.name),
            "Datacenter": "",
            "# Hosts": _s(summary.numHosts) if summary else "",
            "# CPU": "",
            "# Cores": "",
            "# VMs": _s(summary.usageSummary.totalVmCount) if summary and hasattr(summary, "usageSummary") and summary.usageSummary else "",
            "Total CPU MHz": _s(summary.totalCpu) if summary else "",
            "Used CPU MHz": _s(summary.usageSummary.cpuDemandMhz) if summary and hasattr(summary, "usageSummary") and summary.usageSummary else "",
            "Total Memory MiB": _s(summary.totalMemory // (1024 * 1024)) if summary else "",
            "Used Memory MiB": _s(summary.usageSummary.memDemandMB) if summary and hasattr(summary, "usageSummary") and summary.usageSummary else "",
            "DRS enabled": _s(config.drsConfig.enabled) if config and config.drsConfig else "",
            "DRS default VM behavior": _s(config.drsConfig.defaultVmBehavior) if config and config.drsConfig else "",
            "HA enabled": _s(config.dasConfig.enabled) if config and config.dasConfig else "",
            "vMotions": _s(summary.numVmotions) if summary else "",
        })
    return pd.DataFrame(rows).fillna("")


def _collect_vrp(content) -> pd.DataFrame:
    cv = content.viewManager.CreateContainerView(content.rootFolder, [vim.ResourcePool], True)
    rps = list(cv.view)
    cv.Destroy()
    rows = []
    for rp in rps:
        if isinstance(rp, vim.VirtualApp):
            continue  # skip vApps
        parent_name = _s(rp.parent.name) if rp.parent else ""
        config = rp.config
        rows.append({
            "Name": _s(rp.name),
            "Parent": parent_name,
            "CPU Shares": _s(config.cpuAllocation.shares.shares) if config and config.cpuAllocation and config.cpuAllocation.shares else "",
            "CPU Reservation": _s(config.cpuAllocation.reservation) if config and config.cpuAllocation else "",
            "CPU Limit": _s(config.cpuAllocation.limit) if config and config.cpuAllocation else "",
            "Memory Shares": _s(config.memoryAllocation.shares.shares) if config and config.memoryAllocation and config.memoryAllocation.shares else "",
            "Memory Reservation": _s(config.memoryAllocation.reservation) if config and config.memoryAllocation else "",
            "Memory Limit": _s(config.memoryAllocation.limit) if config and config.memoryAllocation else "",
        })
    return pd.DataFrame(rows).fillna("")


def _collect_vhba(hosts: list) -> pd.DataFrame:
    rows = []
    for host in hosts:
        config = host.config
        if not config or not config.storageDevice:
            continue
        for hba in config.storageDevice.hostBusAdapter:
            rows.append({
                "Host": _s(host.name),
                "Device": _s(hba.device),
                "Bus": _s(hba.bus),
                "Status": _s(hba.status),
                "Model": _s(hba.model),
                "Driver": _s(hba.driver),
                "Type": type(hba).__name__,
                "WWN": _s(hba.portWorldWideName) if hasattr(hba, "portWorldWideName") else "",
            })
    return pd.DataFrame(rows).fillna("")


def _collect_vnic(hosts: list) -> pd.DataFrame:
    rows = []
    for host in hosts:
        config = host.config
        if not config or not config.network:
            continue
        for pnic in config.network.pnic:
            rows.append({
                "Host": _s(host.name),
                "Device": _s(pnic.device),
                "MAC": _s(pnic.mac),
                "Driver": _s(pnic.driver),
                "Link speed Mb": _s(pnic.linkSpeed.speedMb) if pnic.linkSpeed else "",
                "Full duplex": _s(pnic.linkSpeed.duplex) if pnic.linkSpeed else "",
                "vSwitch": "",
            })
    return pd.DataFrame(rows).fillna("")


# ---------------------------------------------------------------------------
# Storage tabs
# ---------------------------------------------------------------------------

def _collect_vdatastore(datastores: list) -> pd.DataFrame:
    rows = []
    for ds in datastores:
        summary = ds.summary
        cap_mib = (summary.capacity // (1024 * 1024)) if summary and summary.capacity else 0
        free_mib = (summary.freeSpace // (1024 * 1024)) if summary and summary.freeSpace else 0
        free_pct = round(free_mib / cap_mib * 100, 1) if cap_mib else ""
        host_names = ", ".join(
            h.key.name for h in ds.host if h.key and h.key.name
        ) if ds.host else ""
        num_vms = len(ds.vm) if ds.vm else 0
        rows.append({
            "Name": _s(summary.name) if summary else "",
            "Datacenter": "",
            "Type": _s(summary.type) if summary else "",
            "Accessible": _s(summary.accessible) if summary else "",
            "Capacity MiB": _s(cap_mib),
            "Free MiB": _s(free_mib),
            "Free %": _s(free_pct),
            "# VMs": _s(num_vms),
            "# VMs total": _s(num_vms),
            "Hosts": host_names,
            "URL": _s(summary.url) if summary else "",
        })
    return pd.DataFrame(rows).fillna("")


# ---------------------------------------------------------------------------
# Networking tabs
# ---------------------------------------------------------------------------

def _collect_vswitch(hosts: list) -> pd.DataFrame:
    rows = []
    for host in hosts:
        config = host.config
        if not config or not config.network:
            continue
        for vsw in config.network.vswitch:
            rows.append({
                "Host": _s(host.name),
                "Name": _s(vsw.name),
                "Ports": _s(vsw.numPorts),
                "MTU": _s(vsw.mtu),
                "Allow promiscuous": _s(vsw.spec.policy.security.allowPromiscuous) if vsw.spec and vsw.spec.policy and vsw.spec.policy.security else "",
                "MAC address changes": _s(vsw.spec.policy.security.macChanges) if vsw.spec and vsw.spec.policy and vsw.spec.policy.security else "",
                "Forged transmits": _s(vsw.spec.policy.security.forgedTransmits) if vsw.spec and vsw.spec.policy and vsw.spec.policy.security else "",
            })
    return pd.DataFrame(rows).fillna("")


def _collect_vport(hosts: list) -> pd.DataFrame:
    rows = []
    for host in hosts:
        config = host.config
        if not config or not config.network:
            continue
        for pg in config.network.portgroup:
            spec = pg.spec
            rows.append({
                "Host": _s(host.name),
                "Name": _s(spec.name) if spec else _s(pg.key),
                "vSwitch": _s(spec.vswitchName) if spec else "",
                "VLAN ID": _s(spec.vlanId) if spec else "",
                "Active adapters": "",
                "Allow promiscuous": _s(spec.policy.security.allowPromiscuous) if spec and spec.policy and spec.policy.security else "",
                "MAC address changes": _s(spec.policy.security.macChanges) if spec and spec.policy and spec.policy.security else "",
                "Forged transmits": _s(spec.policy.security.forgedTransmits) if spec and spec.policy and spec.policy.security else "",
            })
    return pd.DataFrame(rows).fillna("")


# ---------------------------------------------------------------------------
# Health / alarms
# ---------------------------------------------------------------------------

def _collect_vhealth(content) -> pd.DataFrame:
    rows = []
    try:
        alarm_mgr = content.alarmManager
        cv = content.viewManager.CreateContainerView(content.rootFolder, [vim.ManagedEntity], True)
        entities = list(cv.view)
        cv.Destroy()
        for entity in entities:
            try:
                alarm_states = alarm_mgr.GetAlarmState(entity)
            except Exception:
                continue
            for state in alarm_states:
                if state.overallStatus in ("green", "gray"):
                    continue
                alarm = state.alarm
                info = alarm.info if alarm else None
                rows.append({
                    "Name": _s(entity.name),
                    "Alarm": _s(info.name) if info else "",
                    "Message": _s(info.description) if info else "",
                    "Message Type": _s(state.overallStatus),
                    "Status": _s(state.overallStatus),
                    "Time": _s(state.time),
                    "Entity type": type(entity).__name__.replace("vim.", ""),
                })
    except Exception:
        pass
    return pd.DataFrame(rows).fillna("")


# ---------------------------------------------------------------------------
# License
# ---------------------------------------------------------------------------

def _collect_vlicense(content) -> pd.DataFrame:
    rows = []
    try:
        for lic in content.licenseManager.licenses:
            rows.append({
                "Product": _s(lic.name),
                "License key": _s(lic.licenseKey),
                "Total": _s(lic.total),
                "Used": _s(lic.used),
                "Cost unit": _s(lic.costUnit),
            })
    except Exception:
        pass
    return pd.DataFrame(rows).fillna("")


# ---------------------------------------------------------------------------
# Storage: multipath + file info
# ---------------------------------------------------------------------------

def _collect_vmultipath(hosts: list) -> pd.DataFrame:
    rows = []
    for host in hosts:
        config = host.config
        if not config or not config.storageDevice:
            continue
        mp_info = getattr(config.storageDevice, "multipathInfo", None)
        if not mp_info:
            continue
        for lun in mp_info.lun:
            for path in getattr(lun, "path", []):
                rows.append({
                    "Host": _s(host.name),
                    "LUN": _s(lun.id),
                    "Path": _s(path.name),
                    "State": _s(path.state),
                    "Adapter": _s(path.adapter),
                    "LUN UUID": _s(getattr(lun, "lunUuid", "")),
                })
    return pd.DataFrame(rows).fillna("")


def _collect_vfileinfo(datastores: list) -> pd.DataFrame:
    """Enumerate files in each datastore via the datastore browser."""
    import time as _time
    rows = []
    for ds in datastores:
        try:
            spec = vim.host.DatastoreBrowser.SearchSpec()
            spec.details = vim.host.DatastoreBrowser.FileInfo.Details(
                fileType=True, fileSize=True, modification=True,
            )
            task = ds.browser.SearchDatastoreSubFolders_Task(
                datastorePath=f"[{ds.summary.name}]", searchSpec=spec
            )
            deadline = _time.monotonic() + 5
            while task.info.state not in ("success", "error") and _time.monotonic() < deadline:
                _time.sleep(0.2)
            if task.info.state != "success":
                continue
            for result in task.info.result:
                for f in result.file:
                    rows.append({
                        "Datastore": _s(ds.summary.name),
                        "Path": _s(result.folderPath),
                        "File": _s(f.path),
                        "Size": _s(getattr(f, "fileSize", "")),
                        "Modified": _s(getattr(f, "modification", "")),
                        "Type": type(f).__name__,
                    })
        except Exception:
            continue
    return pd.DataFrame(rows).fillna("")


# ---------------------------------------------------------------------------
# Networking: distributed switches + VMkernel
# ---------------------------------------------------------------------------

def _get_all_dvswitches(content) -> list:
    cv = content.viewManager.CreateContainerView(
        content.rootFolder, [vim.DistributedVirtualSwitch], True
    )
    dvs_list = list(cv.view)
    cv.Destroy()
    return dvs_list


def _collect_dvswitch(content) -> pd.DataFrame:
    rows = []
    for dvs in _get_all_dvswitches(content):
        try:
            summary = dvs.summary
            config = dvs.config
            num_hosts = 0
            try:
                num_hosts = len(dvs.host) if dvs.host else 0
            except Exception:
                pass
            rows.append({
                "Name": _s(summary.name) if summary else _s(dvs.name),
                "UUID": _s(summary.uuid) if summary else "",
                "Ports": _s(summary.numPorts) if summary else "",
                "Version": _s(config.productInfo.version) if config and config.productInfo else "",
                "Vendor": _s(config.productInfo.vendor) if config and config.productInfo else "",
                "Description": _s(config.description) if config else "",
                "# Hosts": _s(num_hosts),
            })
        except Exception:
            continue
    return pd.DataFrame(rows).fillna("")


def _collect_dvport(content) -> pd.DataFrame:
    rows = []
    for dvs in _get_all_dvswitches(content):
        try:
            dvs_name = _s(dvs.name)
            portgroups = dvs.portgroup or []
        except Exception:
            continue
        for pg in portgroups:
            try:
                config = pg.config
                vlan_id = ""
                try:
                    vlan_id = _s(config.defaultPortConfig.vlan.vlanId)
                except Exception:
                    pass
                rows.append({
                    "DV Switch": dvs_name,
                    "Name": _s(pg.name),
                    "Key": _s(pg.key),
                    "Ports": _s(config.numPorts) if config else "",
                    "Type": _s(config.type) if config else "",
                    "VLAN": vlan_id,
                })
            except Exception:
                continue
    return pd.DataFrame(rows).fillna("")


def _collect_vsc_vmk(hosts: list) -> pd.DataFrame:
    rows = []
    for host in hosts:
        config = host.config
        if not config or not config.network:
            continue
        for vmk in config.network.vnic:
            spec = vmk.spec
            ip = spec.ip if spec else None
            rows.append({
                "Host": _s(host.name),
                "Device": _s(vmk.device),
                "Portgroup": _s(vmk.portgroup),
                "IP Address": _s(ip.ipAddress) if ip else "",
                "Subnet Mask": _s(ip.subnetMask) if ip else "",
                "MAC": _s(spec.mac) if spec else "",
                "MTU": _s(spec.mtu) if spec else "",
                "DHCP": _s(ip.dhcp) if ip else "",
            })
    return pd.DataFrame(rows).fillna("")
