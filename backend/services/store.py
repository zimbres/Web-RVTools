import threading
from typing import Literal
import pandas as pd

_store: dict[str, pd.DataFrame] = {}
_source: Literal["none", "csv", "vcenter"] = "none"
_refresh_thread: threading.Thread | None = None
_stop_event = threading.Event()
_last_refreshed: str | None = None  # set by vcenter_connector after each refresh; None for csv mode
_vcenter_host: str | None = None


def set_store(data: dict[str, pd.DataFrame], source: Literal["csv", "vcenter"]) -> None:
    global _store, _source, _last_refreshed
    stop_refresh_thread()
    _store = data
    _source = source
    _last_refreshed = None  # reset; vcenter_connector sets this after connecting


def clear_store() -> None:
    global _store, _source, _last_refreshed, _vcenter_host
    stop_refresh_thread()
    _store = {}
    _source = "none"
    _last_refreshed = None
    _vcenter_host = None


def get_tabs() -> list[str]:
    return list(_store.keys())


def stop_refresh_thread() -> None:
    global _refresh_thread
    if _refresh_thread is not None and _refresh_thread.is_alive():
        _stop_event.set()
        _refresh_thread.join(timeout=5)
    _refresh_thread = None
    _stop_event.clear()


def set_refresh_thread(thread: threading.Thread) -> None:
    global _refresh_thread
    _refresh_thread = thread
