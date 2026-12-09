"""Snyk Group SSO Connection User model."""

from typing import Self

from clearskies import Model
from clearskies.columns import BelongsToId, BelongsToModel, Boolean, Datetime, Json, Select, String

from clearskies_snyk.backends import SnykBackend
from clearskies_snyk.models.references import snyk_group_reference


class SnykGroupSsoConnectionUser(Model):
    """
    Model for Snyk Group SSO Connection Users.

    This model represents users associated with an SSO connection at the group level.
    Uses the Snyk v2 REST API endpoint: /groups/{group_id}/sso_connections/{sso_id}/users

    ```python
    import clearskies
    from clearskies_snyk.models import SnykGroupSsoConnectionUser


    def my_handler(snyk_group_sso_connection_user: SnykGroupSsoConnectionUser):
        # List users for an SSO connection
        users = snyk_group_sso_connection_user.where("group_id=group-id-123&sso_id=sso-id-456")
        for user in users:
            print(f"User: {user.name} ({user.email})")
    ```
    """

    id_column_name: str = "id"

    # Map 'type' to 'user_type' to avoid shadowing Python's builtin type
    backend = SnykBackend(
        api_to_model_map={
            "type": "user_type",
        },
        can_create=False,
        can_update=False,
    )

    @classmethod
    def destination_name(cls: type[Self]) -> str:
        """Return the slug of the api endpoint for this model."""
        return "groups/{group_id}/sso_connections/{sso_id}/users"

    """
    The unique identifier for the user.
    """
    id = String()

    """
    The ID of the group this user belongs to.
    """
    group_id = BelongsToId(
        snyk_group_reference.SnykGroupReference,
        is_searchable=True,
    )

    """
    The parent group this SSO user belongs to.

    BelongsTo relationship to SnykGroup.
    """
    group = BelongsToModel("group_id")

    """
    The ID of the SSO connection this user is associated with.
    """
    sso_id = String(is_searchable=True)

    """
    The type of resource (user).
    """
    user_type = String()

    """
    The name of the user.
    """
    name = String()

    """
    The username of the user.
    """
    username = String()

    """
    The email of the user.
    """
    email = String()

    """
    Whether the user status is enabled or not.
    """
    active = Boolean()

    """
    Membership information.
    """
    membership = Json()

    """
    The date the membership was established.
    """
    membership_created_at = Datetime()

    """
    Timestamp when the user was created.
    """
    created_at = Datetime()

    """
    Whether the membership is direct or indirect.
    """
    membership_strategy = Select(allowed_values=["direct", "indirect"])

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
