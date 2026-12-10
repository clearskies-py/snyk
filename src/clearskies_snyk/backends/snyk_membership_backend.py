"""Snyk Membership Backend for clearskies v2."""

from typing import Any

import clearskies

from clearskies_snyk.backends import SnykBackend


class SnykMembershipBackend(SnykBackend):
    """
    Specialized backend for Snyk membership resources (group and org memberships).

    This backend extends [`SnykBackend`](snyk_backend.py) to handle the unique JSON:API structure
    used by membership endpoints, where data is sent in `relationships` instead of `attributes`.

    ## Why This Backend Exists

    Unlike most Snyk REST API resources that use the standard JSON:API format with attributes:
    ```json
    {
      "data": {
        "type": "project",
        "attributes": { "name": "...", "slug": "..." }
      }
    }
    ```

    Membership resources use relationships exclusively:
    ```json
    {
      "data": {
        "type": "org_membership",
        "relationships": {
          "user": { "data": { "id": "...", "type": "user" }},
          "role": { "data": { "id": "...", "type": "org_role" }},
          "org": { "data": { "id": "...", "type": "org" }}
        }
      }
    }
    ```

    ## Usage

    This backend is automatically configured for membership models:

    ```python
    from clearskies_snyk.backends import SnykMembershipBackend
    from clearskies_snyk.models import SnykGroupMembership, SnykOrgMembership

    # Used internally by SnykGroupMembership and SnykOrgMembership models
    backend = SnykMembershipBackend(resource_type="membership")
    ```

    ## Key Differences from Standard Backend

    1. **Create Operations**: Builds relationships structure with user, role, and org/group
    2. **Update Operations**: Only sends role relationship (memberships can only change roles)
    3. **Dynamic Types**: Takes org, group or tenant from the model's destination and sets the types
       - `org_membership` / `group_membership` / `tenant_membership`
       - `org_role` / `group_role` / `tenant_role`

    ## Supported Operations

    - **Create**: Add a user to an organization or group with a specific role
    - **Update**: Change a user's role within an organization, group or tenant
    - **Delete**: Remove a user's membership
    - **Query**: List and filter memberships (handled by parent [`SnykBackend`](snyk_backend.py))
    """

    def create_url(self, data: dict[str, Any], model: "clearskies.Model") -> tuple[str, list[str]]:
        """Keep `org_id`/`group_id` in the data: the request body needs them as relationships."""
        url, _ = super().create_url(data, model)
        return url, []

    def update_url(self, id: int | str, data: dict[str, Any], model: "clearskies.Model") -> tuple[str, list[str]]:
        """Keep the routing ids in the data, same as `create_url`."""
        url, _ = super().update_url(id, data, model)
        return url, []

    def _scope(self, model: "clearskies.Model") -> str:
        """Return ``org``, ``group`` or ``tenant``, from the first segment of the model's destination."""
        return model.destination_name().split("/", 1)[0].removesuffix("s")

    def map_create_request(self, data: dict[str, Any], model: "clearskies.Model") -> dict[str, Any]:
        """
        Map create data to JSON:API format with relationships for memberships.

        Memberships don't use the standard `attributes` structure. Instead, they send
        all data as relationships (user, role, and org/group).

        Args:
            data: Dictionary containing user_id, role_id, and either org_id or group_id
            model: The model instance (used to determine destination type)

        Returns:
            JSON:API formatted request body with relationships structure

        Example:
            ```python
            # Input data for org membership
            {"user_id": "abc-123", "role_id": "def-456", "org_id": "ghi-789"}

            # Output format
            {
                "data": {
                    "type": "org_membership",
                    "relationships": {
                        "user": {"data": {"id": "abc-123", "type": "user"}},
                        "role": {"data": {"id": "def-456", "type": "org_role"}},
                        "org": {"data": {"id": "ghi-789", "type": "org"}},
                    },
                }
            }
            ```
        """
        is_org = self._scope(model) == "org"
        membership_type = "org_membership" if is_org else "group_membership"
        role_type = "org_role" if is_org else "group_role"

        # Build the relationships structure
        relationships = {
            "user": {"data": {"id": data.get("user_id"), "type": "user"}},
            "role": {"data": {"id": data.get("role_id"), "type": role_type}},
        }

        # Add org or group relationship based on context
        if is_org:
            relationships["org"] = {"data": {"id": data.get("org_id"), "type": "org"}}
        else:
            # For group memberships, use group_id
            relationships["group"] = {"data": {"id": data.get("group_id"), "type": "group"}}

        return {"data": {"type": membership_type, "relationships": relationships}}

    def map_update_request(self, id: int | str, data: dict[str, Any], model: "clearskies.Model") -> dict[str, Any]:
        """
        Map update data to JSON:API format with relationships for memberships.

        Membership updates only allow changing the role. The request includes an empty
        `attributes` object (required by the API) and only the role relationship.

        Args:
            id: The membership ID being updated
            data: Dictionary containing the new role_id (and possibly org_id/group_id for context)
            model: The model instance being updated

        Returns:
            JSON:API formatted request body with relationships structure

        Example:
            ```python
            # Input data
            {
                "role_id": "new-role-456",
                "org_id": "ghi-789",  # for context
            }

            # Output format
            {
                "data": {
                    "type": "org_membership",
                    "id": "membership-123",
                    "attributes": {},  # Required but empty
                    "relationships": {"role": {"data": {"id": "new-role-456", "type": "org_role"}}},
                }
            }
            ```
        """
        scope = self._scope(model)

        return {
            "data": {
                "type": f"{scope}_membership",
                "id": str(id),
                "attributes": {},  # Required by the API but must be empty
                "relationships": {
                    "role": {"data": {"id": data.get("role_id"), "type": f"{scope}_role"}},
                },
            }
        }
