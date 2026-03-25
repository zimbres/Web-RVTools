import io
import zipfile
import pytest
from services import store


def make_csv(content: str = "VM;Powerstate\nvm-a;poweredOn\n") -> bytes:
    return content.encode()


def make_zip_with_csv() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("RVTools_tabvInfo.csv", "VM;Powerstate\nvm-a;poweredOn\n")
        zf.writestr("RVTools_tabvHost.csv", "Host;Cluster\nesx1;cluster1\n")
    buf.seek(0)
    return buf.read()


def test_upload_csv_files(client):
    response = client.post(
        "/api/upload",
        files=[("files", ("RVTools_tabvInfo.csv", make_csv(), "text/csv"))],
    )
    assert response.status_code == 200
    data = response.json()
    assert data["source"] == "csv"
    assert "vinfo" in data["tabs"]
    assert data["tab_count"] >= 1


def test_upload_multiple_csv_files(client):
    response = client.post(
        "/api/upload",
        files=[
            ("files", ("RVTools_tabvInfo.csv", make_csv(), "text/csv")),
            ("files", ("RVTools_tabvHost.csv",
                       b"Host;Cluster\nesx1;c1\n", "text/csv")),
        ],
    )
    assert response.status_code == 200
    data = response.json()
    assert "vinfo" in data["tabs"]
    assert "vhost" in data["tabs"]


def test_upload_zip(client):
    response = client.post(
        "/api/upload",
        files=[("files", ("export.zip", make_zip_with_csv(),
                           "application/zip"))],
    )
    assert response.status_code == 200
    data = response.json()
    assert "vinfo" in data["tabs"]
    assert "vhost" in data["tabs"]


def test_upload_no_matching_files_returns_422(client):
    response = client.post(
        "/api/upload",
        files=[("files", ("random.csv", b"col\nval\n", "text/csv"))],
    )
    assert response.status_code == 422


def test_upload_replaces_existing_store(client):
    client.post(
        "/api/upload",
        files=[("files", ("RVTools_tabvInfo.csv", make_csv(), "text/csv"))],
    )
    assert "vinfo" in store._store
    client.post(
        "/api/upload",
        files=[("files", ("RVTools_tabvHost.csv",
                           b"Host\nesx1\n", "text/csv"))],
    )
    assert "vinfo" not in store._store
    assert "vhost" in store._store


def test_delete_upload_clears_store(client):
    client.post(
        "/api/upload",
        files=[("files", ("RVTools_tabvInfo.csv", make_csv(), "text/csv"))],
    )
    assert store._store != {}
    response = client.delete("/api/upload")
    assert response.status_code == 200
    assert store._store == {}
    assert store._source == "none"
