"""Reference to SnykTenantRiskModel model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from clearskies.model import ModelClassReference

if TYPE_CHECKING:
    from clearskies_snyk.models.snyk_tenant_risk_model import SnykTenantRiskModel


class SnykTenantRiskModelReference(ModelClassReference["SnykTenantRiskModel"]):
    """Reference to SnykTenantRiskModel model."""

    def get_model_class(self) -> type["SnykTenantRiskModel"]:
        """Return the model class this reference points to."""
        from clearskies_snyk.models import snyk_tenant_risk_model

        return snyk_tenant_risk_model.SnykTenantRiskModel
