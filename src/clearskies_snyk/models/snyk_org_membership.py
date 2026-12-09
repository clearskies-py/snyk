"""Snyk Org Membership model."""

from typing import Self

from clearskies import Model
from clearskies.columns import BelongsToId, BelongsToModel, Boolean, Datetime, Json, String

from clearskies_snyk.backends import SnykMembershipBackend
from clearskies_snyk.models.references import snyk_org_reference


class SnykOrgMembership(Model):
    """
    Model for Snyk Organization Memberships.

    This model represents memberships in a Snyk organization.

    ```python
    import clearskies
    from clearskies_snyk.models import SnykOrgMembership


    def my_handler(snyk_org_membership: SnykOrgMembership):
        # Fetch all memberships for an organization
        memberships = snyk_org_membership.where("org_id=org-id-123")
        for membership in memberships:
            print(f"User: {membership.user_id} - Role: {membership.role_id}")

        # Access the parent organization
        print(f"Org: {membership.org_model.name}")
    ```
    """

    id_column_name: str = "id"

    # Map 'type' to 'membership_type' to avoid shadowing Python's builtin type
    backend = SnykMembershipBackend(
        resource_type="membership",
        api_to_model_map={
            "type": "membership_type",
        },
    )

    @classmethod
    def destination_name(cls: type[Self]) -> str:
        """Return the slug of the api endpoint for this model."""
        return "orgs/{org_id}/memberships"

    """
    The unique identifier for the membership.
    """
    id = String()

    """
    The ID of the group.
    """
    group_id = String()

    """
    The ID of the organization this membership belongs to.
    """
    org_id = BelongsToId(
        snyk_org_reference.SnykOrgReference,
        is_searchable=True,
    )

    """
    The parent organization this membership belongs to.

    BelongsTo relationship to SnykOrg.
    Note: Named 'org_model' to avoid conflict with 'org' Json column.
    """
    org_model = BelongsToModel("org_id")

    """
    User information as JSON object.
    """
    user = Json(is_temporary=True)

    """
    Role information as JSON object.
    """
    role = Json(is_temporary=True)

    """
    Organization information as JSON object.
    """
    org = Json(is_temporary=True)

    """
    The type of membership.
    """
    membership_type = String()

    """
    The ID of the user.
    """
    user_id = String()

    """
    The ID of the role.
    """
    role_id = String()

    """
    Timestamp of when the membership was created.
    """
    created_at = Datetime(is_temporary=True)

    """
    Whether access requests are enabled.
    """
    access_requests_enabled = Boolean()

    """
    Timestamp when last updated.
    """
    updated_at = Datetime()

    """
    Whether this is a personal org.
    """
    is_personal = Boolean()

    """
    URL-friendly slug.
    """
    slug = String()

    """
    Filter by email.
    """
    email = String(is_searchable=True, is_temporary=True)

    """
    Filter by username.
    """
    username = String(is_searchable=True, is_temporary=True)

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
    Expand related resources.
    """
    expand = String(is_searchable=True, is_temporary=True)

    """
    Name of the organization.
    """
    name = String()
