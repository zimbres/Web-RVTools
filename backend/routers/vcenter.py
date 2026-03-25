import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services import store, vcenter_connector
from models import SourceResponse

router = APIRouter(prefix="/api/vcenter")
log = logging.getLogger(__name__)


class ConnectRequest(BaseModel):
    host: str
    username: str
    password: str
    ignore_ssl: bool = False


def _friendly(exc: Exception) -> str:
    """Map pyVmomi / network exceptions to short human-readable messages."""
    name = type(exc).__name__
    if "InvalidLogin" in name:
        return "Invalid username or password."
    if "NoPermission" in name:
        return "Account does not have permission to access this vCenter."
    if "HostNotFound" in name or "gaierror" in name.lower():
        return "Cannot reach vCenter host — check the hostname or IP."
    if "SSLError" in name or "CERTIFICATE_VERIFY_FAILED" in str(exc):
        return "SSL certificate error — enable 'Ignore SSL certificate' and try again."
    if "ConnectionRefused" in name or "ConnectionRefusedError" in name:
        return "Connection refused — check that vCenter is reachable on port 443."
    # Generic fallback — log the full repr for debugging
    return "Connection failed — check host, credentials and network."


@router.post("/connect", response_model=SourceResponse)
def vcenter_connect(req: ConnectRequest):
    try:
        vcenter_connector.connect(
            req.host, req.username, req.password, req.ignore_ssl
        )
    except Exception as e:
        log.error("vCenter connect error (%s): %s", type(e).__name__, e)
        raise HTTPException(status_code=400, detail=_friendly(e))

    store._vcenter_host = req.host
    tabs = store.get_tabs()
    return SourceResponse(
        source="vcenter",
        connected=True,
        tab_count=len(tabs),
        tabs=tabs,
        last_refreshed=getattr(store, "_last_refreshed", None),
        vcenter_host=req.host,
    )


@router.delete("/disconnect")
def vcenter_disconnect():
    store.clear_store()
    return {"status": "disconnected"}
