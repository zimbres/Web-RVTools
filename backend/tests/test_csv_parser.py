import io
import zipfile
import pandas as pd
import pytest
from pathlib import Path
from services.csv_parser import parse_csv_files, parse_zip, filename_to_tab_name

# Worktree structure: .worktrees/web-rvtools/backend/tests/test_csv_parser.py
# Up 5 levels from test file gets us to rvtools repo root where RVTools_export_all is
SAMPLE_DIR = Path(__file__).resolve().parents[4] / "RVTools_export_all"


def make_csv_bytes(content: str) -> bytes:
    return content.encode("utf-8")


def test_filename_to_tab_name():
    assert filename_to_tab_name("RVTools_tabvInfo.csv") == "vinfo"
    assert filename_to_tab_name("RVTools_tabdvSwitch.csv") == "dvswitch"
    assert filename_to_tab_name("RVTools_tabvSC_VMK.csv") == "vsc_vmk"


def test_parse_csv_files_semicolon_delimiter():
    csv_content = b"VM;Powerstate;CPUs\nvm-a;poweredOn;2\nvm-b;poweredOff;4\n"
    result = parse_csv_files([("RVTools_tabvInfo.csv", io.BytesIO(csv_content))])
    assert "vinfo" in result
    assert len(result["vinfo"]) == 2
    assert list(result["vinfo"]["VM"]) == ["vm-a", "vm-b"]


def test_parse_csv_files_ignores_non_rvtools_files():
    csv_content = b"col\nval\n"
    result = parse_csv_files([("random_file.csv", io.BytesIO(csv_content))])
    assert result == {}


def test_parse_zip_flat():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(
            "RVTools_tabvInfo.csv",
            "VM;Powerstate\nvm-a;poweredOn\n",
        )
        zf.writestr("README.txt", "ignore me")
    buf.seek(0)
    result = parse_zip(buf)
    assert "vinfo" in result
    assert "readme" not in result


def test_parse_zip_one_level_deep():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(
            "export/RVTools_tabvHost.csv",
            "Host;Cluster\nesx1;cluster1\n",
        )
    buf.seek(0)
    result = parse_zip(buf)
    assert "vhost" in result


def test_parse_zip_too_deep_ignored():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(
            "a/b/RVTools_tabvHost.csv",
            "Host;Cluster\nesx1;cluster1\n",
        )
    buf.seek(0)
    result = parse_zip(buf)
    assert result == {}


def test_parse_real_csv_files():
    """Integration test against real export data."""
    if not SAMPLE_DIR.exists():
        pytest.skip("RVTools_export_all not present")
    files = []
    for path in SAMPLE_DIR.glob("RVTools_tab*.csv"):
        files.append((path.name, open(path, "rb")))
    result = parse_csv_files(files)
    for f in files:
        f[1].close()
    assert "vinfo" in result
    assert "vhost" in result
    assert len(result) >= 20
