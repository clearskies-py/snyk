"""Snyk Group SSO Connection model."""

from typing import Self

from clearskies import Model
from clearskies.columns import BelongsToId, BelongsToModel, Boolean, Datetime, HasMany, String

from clearskies_snyk.backends import SnykBackend
from clearskies_snyk.models.references import snyk_group_reference, snyk_group_sso_connection_user_reference


class SnykGroupSsoConnection(Model):
    """
    Model for Snyk Group SSO Connections.

    This model represents SSO connections at the group level.
    Uses the Snyk v2 REST API endpoint: /groups/{group_id}/sso_connections

    ```python
    import clearskies
    from clearskies_snyk.models import SnykGroupSsoConnection


    def my_handler(snyk_group_sso_connection: SnykGroupSsoConnection):
        # List SSO connections for a group
        connections = snyk_group_sso_connection.where("group_id=group-id-123")
        for conn in connections:
            print(f"SSO Connection: {conn.name}")
    ```
    """

    id_column_name: str = "id"

    # Map 'type' to 'connection_type' to avoid shadowing Python's builtin type
    backend = SnykBackend(
        api_to_model_map={
            "type": "connection_type",
        },
        can_create=False,
        can_update=False,
        can_delete=False,
    )

    @classmethod
    def destination_name(cls: type[Self]) -> str:
        """Return the slug of the api endpoint for this model."""
        return "groups/{group_id}/sso_connections"

    """
    The unique identifier for the SSO connection.
    """
    id = String()

    """
    The ID of the group this SSO connection belongs to.
    """
    group_id = BelongsToId(
        snyk_group_reference.SnykGroupReference,
        is_searchable=True,
    )

    """
    The parent group this SSO connection belongs to.

    BelongsTo relationship to SnykGroup.
    """
    group = BelongsToModel("group_id")

    """
    Users provisioned through this SSO connection.

    HasMany relationship to SnykGroupSsoConnectionUser.
    """
    users = HasMany(
        snyk_group_sso_connection_user_reference.SnykGroupSsoConnectionUserReference,
        foreign_column_name="sso_id",
        where=lambda model, parent: model.where(f"group_id={parent.group_id}"),
        is_writeable=False,
    )

    """
    The type of resource (sso_connection).
    """
    connection_type = String()

    """
    The display name of the SSO connection.
    """
    name = String()

    """
    Timestamp when created.
    """
    created_at = Datetime()

    """
    Timestamp when last updated.
    """
    updated_at = Datetime()

    """
    Email associated with the connection.
    """
    email = String()

    """
    Username associated with the connection.
    """
    username = String()

    """
    Filter by user ID.
    """
    user_id = String(is_searchable=True, is_temporary=True)

    """
    Filter by organization name.
    """
    org_name = String(is_searchable=True, is_temporary=True)

    """
    Filter by role name.
    """
    role_name = String(is_searchable=True, is_temporary=True)

    """
    Sort field.
    """
    sort_by = String(is_searchable=True, is_temporary=True)  # ty: ignore[incompatible-attribute-override]

    """
    Sort order.
    """
    sort_order = String(is_searchable=True, is_temporary=True)

    """
    Cascade membership changes.
    """
    cascade = Boolean(is_searchable=True, is_temporary=True)

    """
    Include group membership count.
    """
    include_group_membership_count = Boolean(is_searchable=True, is_temporary=True)
