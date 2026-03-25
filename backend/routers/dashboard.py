from fastapi import APIRouter
from services import store
from services.dashboard_aggregator import aggregate_dashboard
from models import DashboardResponse

router = APIRouter(prefix="/api")


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard():
    return aggregate_dashboard(store._store)
