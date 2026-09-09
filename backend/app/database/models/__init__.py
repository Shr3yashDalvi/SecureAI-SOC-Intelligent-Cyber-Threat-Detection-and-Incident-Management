"""ORM model package. Importing this module registers all tables on Base.metadata."""

from app.database.models.auth import Role, User, UserRole
from app.database.models.detection import (
    AnalystFeedback,
    AnomalyResult,
    BehaviourProfile,
    DetectionRule,
    MLPrediction,
    ModelVersion,
    RiskAssessment,
    RuleResult,
)
from app.database.models.events import SecurityEvent
from app.database.models.features import EventFeatureSnapshot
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
    "EventFeatureSnapshot",
    "DetectionRule",
    "RuleResult",
    "MLPrediction",
    "AnomalyResult",
    "BehaviourProfile",
    "RiskAssessment",
    "ModelVersion",
    "AnalystFeedback",
    "Alert",
    "Incident",
    "IncidentNote",
    "IncidentAction",
    "AuditLog",
]
