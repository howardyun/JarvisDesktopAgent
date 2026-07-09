from backend.permissions.confirm_guard import requires_confirmation
from backend.permissions.risk_level import RiskLevel


def test_requires_confirmation_for_high_risk() -> None:
    assert requires_confirmation(RiskLevel.HIGH)
    assert not requires_confirmation(RiskLevel.LOW)
