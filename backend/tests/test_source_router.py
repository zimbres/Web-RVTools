def test_source_returns_none_when_empty(client):
    response = client.get("/api/source")
    assert response.status_code == 200
    data = response.json()
    assert data["source"] == "none"
    assert data["connected"] is False
    assert data["tab_count"] == 0
    assert data["tabs"] == []
    assert data["last_refreshed"] is None


def test_source_returns_csv_after_upload(client):
    client.post(
        "/api/upload",
        files=[("files", ("RVTools_tabvInfo.csv",
                           b"VM\nvm-a\n", "text/csv"))],
    )
    response = client.get("/api/source")
    data = response.json()
    assert data["source"] == "csv"
    assert data["connected"] is True
    assert data["tab_count"] == 1
    assert "vinfo" in data["tabs"]
    assert data["last_refreshed"] is None
