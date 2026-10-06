from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.deps import AuthContext, require_any_role
from app.dashboard.schemas import DashboardOverview
from app.dashboard.service import build_overview
from app.database.session import get_db

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
dashboard_reader = require_any_role("SECURITY_ANALYST", "ADMIN", "AUDITOR")


@router.get("/overview", response_model=DashboardOverview)
def overview(
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(dashboard_reader),
) -> dict:
    """Return a bounded, read-only aggregation for SOC role dashboards."""
    return build_overview(db)
