"""Snyk Test Component Finding model."""

from typing import Self

from clearskies import Model
from clearskies.columns import BelongsToId, BelongsToModel, Boolean, Json, String

from clearskies_snyk.backends import SnykBackend
from clearskies_snyk.models.references import snyk_org_reference


class SnykTestComponentFinding(Model):
    """
    Model for findings of a component in a Snyk test.

    Uses the Snyk v2 REST API endpoint:
    `/orgs/{org_id}/tests/{test_id}/components/{component_id}/findings`

    ```python
    import clearskies
    from clearskies_snyk.models import SnykTestComponentFinding


    def my_handler(snyk_test_component_finding: SnykTestComponentFinding):
        findings = (
            snyk_test_component_finding.where("org_id=org-id-123")
            .where("test_id=test-id-123")
            .where("component_id=component-id-123")
        )
        for finding in findings:
            print(f"{finding.title} (failed test: {finding.cause_of_failure})")
    ```
    """

    id_column_name: str = "id"

    # Map 'type' to 'finding_resource_type'; the 'finding_type' attribute already exists
    backend = SnykBackend(
        api_to_model_map={
            "type": "finding_resource_type",
        },
        can_create=False,
        can_update=False,
        can_delete=False,
    )

    @classmethod
    def destination_name(cls: type[Self]) -> str:
        """Return the slug of the api endpoint for this model."""
        return "orgs/{org_id}/tests/{test_id}/components/{component_id}/findings"

    """
    The unique identifier for the finding.
    """
    id = String()

    """
    The ID of the organization the test belongs to.
    """
    org_id = BelongsToId(
        snyk_org_reference.SnykOrgReference,
        is_searchable=True,
    )

    """
    The parent organization.

    BelongsTo relationship to SnykOrg.
    """
    org = BelongsToModel("org_id")

    """
    The ID of the test.
    """
    test_id = String(is_searchable=True)

    """
    The ID of the tested component.
    """
    component_id = String(is_searchable=True)

    """
    The JSON:API resource type (findings).
    """
    finding_resource_type = String()

    """
    The ID of the related asset, from the relationship.
    """
    asset_id = String()

    """
    The ID of the related fix, from the relationship.
    """
    fix_id = String()

    """
    The ID of the related policy, from the relationship.
    """
    policy_id = String()

    """
    The ID of the related project, from the relationship.
    """
    project_id = String()

    """
    Whether this finding caused the test outcome to fail.
    """
    cause_of_failure = Boolean()

    """
    A test-scoped key referring to the component in which the finding originated.
    """
    component_key = Json()

    """
    A longer human-readable description of the finding.
    """
    description = String()

    """
    Supporting evidence for the finding in other security domains.
    """
    evidence = Json()

    """
    Type of finding.
    """
    finding_type = String()

    """
    An opaque key for aggregating the finding across multiple test executions.
    """
    key = String()

    """
    Locations in the tested component's contents where the finding may be found.
    """
    locations = Json()

    """
    Attributes which have been modified by policy decisions.
    """
    policy_modifications = Json()

    """
    Problems representing the finding in other security domains and systems.
    """
    problems = Json()

    """
    Qualitative ratings on the finding.
    """
    rating = Json()

    """
    Qualitative risk analysis on the finding.
    """
    risk = Json()

    """
    Whether the finding is suppressed by a policy decision.
    """
    suppression = Json()

    """
    A human-readable title for the finding.
    """
    title = String()
