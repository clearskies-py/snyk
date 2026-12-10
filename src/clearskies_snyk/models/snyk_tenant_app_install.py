"""Snyk Tenant App Install model."""

from typing import Self

from clearskies import Model
from clearskies.columns import BelongsToId, BelongsToModel, Datetime, Json, String

from clearskies_snyk.backends import SnykBackend
from clearskies_snyk.models.references import snyk_tenant_reference


class SnykTenantAppInstall(Model):
    """
    Model for Snyk Tenant App Installs.

    This model represents installed Snyk Apps at the tenant level.

    Uses the Snyk v2 REST API endpoint: `/tenants/{tenant_id}/apps/installs`

    ```python
    import clearskies
    from clearskies_snyk.models import SnykTenantAppInstall


    def my_handler(snyk_tenant_app_install: SnykTenantAppInstall):
        # Fetch all app installs for a tenant
        installs = snyk_tenant_app_install.where("tenant_id=tenant-id-123")
        for install in installs:
            print(f"Install: {install.id} - App: {install.app_id}")

        # Revoke an app install
        install.delete()
    ```

    Creating installs is not supported: the API expects the app as a top-level JSON:API
    relationship, which the Snyk backend does not send.
    """

    id_column_name: str = "id"

    backend = SnykBackend(resource_type="app_install", can_create=False, can_update=False)

    @classmethod
    def destination_name(cls: type[Self]) -> str:
        """Return the slug of the api endpoint for this model."""
        return "tenants/{tenant_id}/apps/installs"

    """
    The unique identifier for the app install.
    """
    id = String()

    """
    The ID of the tenant this install belongs to.
    """
    tenant_id = BelongsToId(
        snyk_tenant_reference.SnykTenantReference,
        is_searchable=True,
    )

    """
    The parent tenant this install belongs to.

    BelongsTo relationship to SnykTenant.
    """
    tenant = BelongsToModel("tenant_id")

    """
    The ID of the app that was installed.
    """
    app_id = String()

    """
    App information from the relationship (id, client_id, context, name, scopes).
    """
    app = Json()

    """
    The OAuth2 client ID of the installed app. Only set for non-interactive app installs.
    """
    client_id = String()

    """
    Timestamp of when the app was first installed.
    """
    installed_at = Datetime()

    """
    Expand related resources in the response.
    """
    expand = String(is_searchable=True, is_temporary=True)
