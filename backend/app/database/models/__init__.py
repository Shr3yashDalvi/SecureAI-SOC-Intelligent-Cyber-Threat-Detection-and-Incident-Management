"""ORM model package. Importing this module registers all tables on Base.metadata."""

from app.database.models.auth import Role, User, UserRole
from app.database.models.detection import BehaviourProfile, DetectionRule, ModelVersion, RiskAssessment
from app.database.models.events import SecurityEvent
from app.database.models.portal import CompanyFile, FilePermission
from app.database.models.sessions import UserDevice, UserSession
from app.database.models.soc import Alert, AuditLog, Incident, IncidentAction, IncidentNote

__all__ = [
    "User",
    "Role",
    "UserRole",
    "UserSession",
    "UserDevice",
    "CompanyFile",
    "FilePermission",
    "SecurityEvent",
    "DetectionRule",
    "BehaviourProfile",
    "RiskAssessment",
    "ModelVersion",
    "Alert",
    "Incident",
    "IncidentNote",
    "IncidentAction",
    "AuditLog",
]
