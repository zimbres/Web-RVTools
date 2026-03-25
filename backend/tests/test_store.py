import threading
import time
import pandas as pd
import pytest
from services import store


def test_store_starts_empty():
    assert store._store == {}
    assert store._source == "none"


def test_set_store_replaces_data():
    initial = {"vinfo": pd.DataFrame([{"VM": "a"}])}
    store.set_store(initial, "csv")
    assert "vinfo" in store._store
    assert store._source == "csv"
    # Replace
    store.set_store({"vhost": pd.DataFrame([{"Host": "h"}])}, "csv")
    assert "vhost" in store._store
    assert "vinfo" not in store._store


def test_clear_store():
    store.set_store({"vinfo": pd.DataFrame()}, "csv")
    store.clear_store()
    assert store._store == {}
    assert store._source == "none"


def test_get_tabs():
    store.set_store(
        {"vinfo": pd.DataFrame(), "vhost": pd.DataFrame()}, "csv"
    )
    tabs = store.get_tabs()
    assert set(tabs) == {"vinfo", "vhost"}


def test_stop_refresh_thread_no_op_when_none():
    # Should not raise even if no thread is running
    store.stop_refresh_thread()


def test_refresh_thread_is_stopped_and_store_cleared():
    called = []

    def fake_refresh():
        while not store._stop_event.is_set():
            called.append(1)
            time.sleep(0.05)

    store._stop_event.clear()
    t = threading.Thread(target=fake_refresh, daemon=True)
    t.start()
    store._refresh_thread = t

    store.clear_store()
    assert store._store == {}
    assert store._source == "none"
    assert not store._stop_event.is_set()  # Event should be cleared for next cycle
    t.join(timeout=1)
    assert not t.is_alive()
