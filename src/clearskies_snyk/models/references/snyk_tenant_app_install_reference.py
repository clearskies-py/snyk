"""Reference to SnykTenantAppInstall model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from clearskies.model import ModelClassReference

if TYPE_CHECKING:
    from clearskies_snyk.models.snyk_tenant_app_install import SnykTenantAppInstall


class SnykTenantAppInstallReference(ModelClassReference["SnykTenantAppInstall"]):
    """Reference to SnykTenantAppInstall model."""

    def get_model_class(self) -> type["SnykTenantAppInstall"]:
        """Return the model class this reference points to."""
        from clearskies_snyk.models import snyk_tenant_app_install

        return snyk_tenant_app_install.SnykTenantAppInstall
