def test_tabs_empty(client):
    response = client.get("/api/tabs")
    assert response.status_code == 200
    assert response.json()["tabs"] == []


def test_tabs_returns_available(client, populated_store):
    response = client.get("/api/tabs")
    tabs = response.json()["tabs"]
    assert "vinfo" in tabs
    assert "vhost" in tabs


def test_tab_columns(client, populated_store):
    response = client.get("/api/tab/vinfo/columns")
    assert response.status_code == 200
    data = response.json()
    names = [c["name"] for c in data["columns"]]
    assert "VM" in names
    assert "Powerstate" in names


def test_tab_unknown_returns_404(client, populated_store):
    response = client.get("/api/tab/doesnotexist/columns")
    assert response.status_code == 404


def test_tab_data_pagination(client, populated_store):
    response = client.get("/api/tab/vinfo?page=1&size=1")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["rows"]) == 1
    assert data["page"] == 1


def test_tab_data_search(client, populated_store):
    response = client.get("/api/tab/vinfo?search=vm-a")
    data = response.json()
    assert data["total"] == 1
    assert data["rows"][0]["VM"] == "vm-a"


def test_tab_data_col_val_exact(client, populated_store):
    response = client.get("/api/tab/vinfo?col=Powerstate&val=poweredOn")
    data = response.json()
    assert data["total"] == 1
    assert data["rows"][0]["VM"] == "vm-a"


def test_tab_data_col_val_contains_for_hosts(client, populated_store):
    """vDatastore Hosts column uses contains matching."""
    response = client.get("/api/tab/vdatastore?col=Hosts&val=esx1.example.com")
    data = response.json()
    assert data["total"] == 1


def test_tab_data_search_and_col_val_combined(client, populated_store):
    response = client.get("/api/tab/vinfo?col=Powerstate&val=poweredOn&search=vm-a")
    data = response.json()
    assert data["total"] == 1
