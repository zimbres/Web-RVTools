from fastapi import APIRouter
from services import store
from models import SourceResponse

router = APIRouter(prefix="/api")


@router.get("/source", response_model=SourceResponse)
def get_source():
    tabs = store.get_tabs()
    return SourceResponse(
        source=store._source,
        connected=store._source != "none",
        tab_count=len(tabs),
        tabs=tabs,
        last_refreshed=getattr(store, "_last_refreshed", None),
        vcenter_host=store._vcenter_host,
    )
