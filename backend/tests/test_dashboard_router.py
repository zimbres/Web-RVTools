def test_dashboard_returns_zeros_when_empty(client):
    response = client.get("/api/dashboard")
    assert response.status_code == 200
    data = response.json()
    assert data["vms"]["total"] == 0
    assert data["infrastructure"]["host_count"] == 0


def test_dashboard_returns_data_after_upload(client, populated_store):
    response = client.get("/api/dashboard")
    assert response.status_code == 200
    data = response.json()
    assert data["vms"]["total"] == 2
    assert data["vms"]["powered_on"] == 1
    assert data["infrastructure"]["host_count"] == 1
    assert data["storage"]["datastore_count"] == 1
    assert data["alerts"]["old_snapshots"] == 1
