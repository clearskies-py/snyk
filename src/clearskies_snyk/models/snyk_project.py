"""Snyk Project model."""

from typing import Self

from clearskies import Model
from clearskies.columns import BelongsToId, BelongsToModel, Boolean, Datetime, HasMany, HasOne, Json, Select, String

from clearskies_snyk.backends import SnykBackend
from clearskies_snyk.columns import ProjectTagList, SelectList
from clearskies_snyk.models.references import (
    snyk_org_issue_reference,
    snyk_org_reference,
    snyk_project_history_reference,
    snyk_project_ignore_reference,
    snyk_project_sbom_reference,
    snyk_target_reference,
)


class SnykProject(Model):
    """
    Model for Snyk Projects.

    This model represents projects in Snyk. Projects are the primary unit of scanning
    in Snyk and are associated with a target (repository, container image, etc.).

    ```python
    import clearskies
    from clearskies_snyk.models import SnykProject


    def my_handler(snyk_project: SnykProject):
        # Fetch all projects for an organization
        projects = snyk_project.where("org_id=org-id-123")
        for project in projects:
            print(f"Project: {project.name} ({project.status})")

        # Find a specific project
        project = projects.find("id=project-id-456")
        print(project.name)

        # Access parent organization
        print(f"Org: {project.org.name}")

        # Access parent target
        print(f"Target: {project.target.display_name}")
    ```

    Fix pull requests have no list endpoint (POST only), so there is no relationship for them;
    create one with `SnykFixPullRequest.create({"org_id": ..., "project_id": ..., "issue_ids": [...]})`.
    """

    id_column_name: str = "id"

    # orgs/{org_id}/projects: query=True, create=False, update=True, delete=True
    # Map API field 'type' to 'project_type' to avoid shadowing builtin
    backend = SnykBackend(
        api_to_model_map={
            "type": "project_type",
        },
        can_create=False,
        can_count=True,
        update_relationships=True,
        resource_type="project",
    )

    @classmethod
    def destination_name(cls: type[Self]) -> str:
        """Return the slug of the api endpoint for this model."""
        return "orgs/{org_id}/projects"

    """
    The unique identifier for the project.
    """
    id = String()

    """
    The ID of the organization this project belongs to.
    """
    org_id = BelongsToId(
        snyk_org_reference.SnykOrgReference,
        is_searchable=True,
    )

    """
    The parent organization this project belongs to.

    BelongsTo relationship to SnykOrg.
    """
    org = BelongsToModel("org_id")

    """
    The ID of the group this project belongs to.
    """
    group_id = String(is_searchable=True)

    """
    The human-readable name of the project.
    """
    name = String()

    """
    The origin of the project (e.g., github, gitlab, cli).
    """
    origin = String()

    """
    Search parameter: Filter by origins.
    """
    origins = String(is_searchable=True, is_temporary=True)

    """
    The integration profile the project's target was imported through.

    Only returned when fetching a single project in an org with multiple accounts for the integration.
    """
    profile_name = String()

    """
    The type of the project (e.g., npm, pip, maven).
    Mapped from API field 'type' to avoid shadowing builtin.
    """
    project_type = String()

    """
    Search parameter: Filter by types.
    """
    types = String(is_searchable=True, is_temporary=True)

    """
    Build arguments for the project.
    """
    build_args = Json()

    """
    Timestamp of when the project was created.
    """
    created = Datetime()

    """
    The business criticality of the project.
    Snyk API requires this to be an array of values.
    """
    business_criticality = SelectList(
        allowed_values=[
            "critical",
            "high",
            "medium",
            "low",
        ],
    )

    """
    The environment of the project.
    Snyk API requires this to be an array of values.
    """
    environment = SelectList(
        allowed_values=[
            "frontend",
            "backend",
            "internal",
            "external",
            "mobile",
            "saas",
            "onprem",
            "hosted",
            "distributed",
        ],
    )

    """
    The lifecycle stage of the project.
    Snyk API requires this to be an array of values.
    """
    lifecycle = SelectList(
        allowed_values=[
            "production",
            "development",
            "sandbox",
        ],
    )

    """
    Whether the project is read-only.
    """
    read_only = Boolean()

    """
    Project settings.
    """
    settings = Json()

    """
    The status of the project.
    """
    status = Select(
        allowed_values=[
            "active",
            "inactive",
        ],
    )

    """
    Tags associated with the project.
    """
    tags = ProjectTagList()

    """
    The target file for the project.
    """
    target_file = String()

    """
    The target reference (branch, tag, etc.).
    """
    target_reference = String()

    """
    The target runtime for the project.
    """
    target_runtime = String()

    """
    The ID of the user who imported the project.
    """
    importer_id = String()

    """
    The ID of the project owner.
    """
    owner_id = String()

    """
    The ID of the target this project belongs to.
    """
    target_id = BelongsToId(
        snyk_target_reference.SnykTargetReference,
    )

    """
    The parent target this project belongs to.

    BelongsTo relationship to SnykTarget.
    """
    target = BelongsToModel("target_id")

    """
    History snapshots for this project.

    HasMany relationship to SnykProjectHistory.
    """
    history = HasMany(
        snyk_project_history_reference.SnykProjectHistoryReference,
        foreign_column_name="project_id",
        where=lambda model, parent: model.where(f"org_id={parent.org_id}"),
    )

    """
    Ignored issues in this project.

    HasMany relationship to SnykProjectIgnore.
    """
    ignores = HasMany(
        snyk_project_ignore_reference.SnykProjectIgnoreReference,
        foreign_column_name="project_id",
        where=lambda model, parent: model.where(f"org_id={parent.org_id}"),
    )

    """
    SBOM export for this project.

    HasOne relationship to SnykProjectSbom.
    """
    sbom = HasOne(
        snyk_project_sbom_reference.SnykProjectSbomReference,
        foreign_column_name="project_id",
        where=lambda model, parent: model.where(f"org_id={parent.org_id}"),
    )

    """
    Issues found in this project.

    HasMany relationship to SnykOrgIssue (filtered on `scan_item.id` + `scan_item.type=project`).
    """
    issues = HasMany(
        snyk_org_issue_reference.SnykOrgIssueReference,
        foreign_column_name="scan_item_id",
        where=[lambda model, parent: model.where(f"org_id={parent.org_id}"), "scan_item_type=project"],
        is_writeable=False,
    )

    """
    Filter projects monitored via CLI before this date.
    """
    cli_monitored_before = Datetime(is_searchable=True, is_temporary=True)

    """
    Filter projects monitored via CLI after this date.
    """
    cli_monitored_after = Datetime(is_searchable=True, is_temporary=True)

    """
    Expand related resources.
    """
    expand = String(is_searchable=True, is_temporary=True)

    """
    Filter by project IDs.
    """
    ids = String(is_searchable=True, is_temporary=True)

    """
    Filter by importing user public ID.
    """
    importing_user_public_id = String(is_searchable=True, is_temporary=True)

    """
    Return only metadata count.
    """
    meta_count = Select(allowed_values=["only"], is_searchable=True, is_temporary=True)

    """
    Include latest dependency total in response.
    """
    meta_latest_dependency_total = Boolean(is_searchable=True, is_temporary=True)

    """
    Include latest issue counts in response.
    """
    meta_latest_issue_counts = Boolean(is_searchable=True, is_temporary=True)

    """
    Filter by project names.
    """
    names = String(is_searchable=True, is_temporary=True)

    """
    Filter projects whose name starts with given value.
    """
    names_start_with = String(is_searchable=True, is_temporary=True)
