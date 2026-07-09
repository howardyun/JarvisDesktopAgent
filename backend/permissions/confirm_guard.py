"""Confirmation guard for risky actions."""

from backend.permissions.risk_level import RiskLevel


def requires_confirmation(risk_level: RiskLevel) -> bool:
    """Return whether an action needs user confirmation."""
    return risk_level in {RiskLevel.MEDIUM, RiskLevel.HIGH}
