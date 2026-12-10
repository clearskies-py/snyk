"""Snyk Tenant Risk Model model."""

from typing import Self

from clearskies import Model
from clearskies.columns import BelongsToId, BelongsToModel, Boolean, Datetime, Float, Json, Select, String

from clearskies_snyk.backends import SnykBackend
from clearskies_snyk.models.references import snyk_tenant_reference


class SnykTenantRiskModel(Model):
    """
    Model for AI models in the Snyk Risk Database.

    This model represents AI models (e.g. LLMs) tracked in Snyk's Risk Database,
    with their provider details and risk assessment.

    Uses the Snyk v2 REST API endpoint: `/tenants/{tenant_id}/risk_db/models`

    ```python
    import clearskies
    from clearskies_snyk.models import SnykTenantRiskModel


    def my_handler(snyk_tenant_risk_model: SnykTenantRiskModel):
        # Fetch assessed models from one provider
        models = (
            snyk_tenant_risk_model.where("tenant_id=tenant-id-123")
            .where("provider=example-provider")
            .where("has_risk_assessment=true")
        )
        for model in models:
            print(f"{model.provider_name} {model.source_id}: {model.overall_risk_score}")
    ```
    """

    id_column_name: str = "id"

    backend = SnykBackend(
        api_to_model_map={
            "type": "model_resource_type",
        },
        can_create=False,
        can_update=False,
        can_delete=False,
    )

    @classmethod
    def destination_name(cls: type[Self]) -> str:
        """Return the slug of the api endpoint for this model."""
        return "tenants/{tenant_id}/risk_db/models"

    """
    The unique identifier for the model.
    """
    id = String()

    """
    The ID of the tenant this model is listed for.
    """
    tenant_id = BelongsToId(
        snyk_tenant_reference.SnykTenantReference,
        is_searchable=True,
    )

    """
    The parent tenant.

    BelongsTo relationship to SnykTenant.
    """
    tenant = BelongsToModel("tenant_id")

    """
    The JSON:API resource type (model).
    """
    model_resource_type = String()

    """
    Access information for the model.
    """
    access_info = Json()

    """
    Model architectures.
    """
    architectures = Json()

    """
    Capability assessment of the model.
    """
    capability_assessment = Json()

    """
    Maximum context window in tokens.
    """
    context_length = Float()

    """
    ISO 3166-1 alpha-2 country code of the provider.
    """
    country_of_origin = String()

    """
    When the model is or was deprecated by its provider.
    """
    deprecation_date = Datetime()

    """
    Whether the model has risk scores.
    """
    has_risk_assessment = Boolean(is_searchable=True)

    """
    Supported input modalities.
    """
    inputs = Json()

    """
    When the model's data was last updated in Snyk's Risk Database.
    """
    last_updated = Datetime()

    """
    The model family.
    """
    model_family = String()

    """
    The model type.
    """
    model_type = String()

    """
    The model variant.
    """
    model_variant = String()

    """
    Supported output modalities.
    """
    outputs = Json()

    """
    Overall risk score. Omitted when unknown or when the tenant is not entitled to it.
    """
    overall_risk_score = Float()

    """
    Approximate parameter count as published upstream.
    """
    parameters = String()

    """
    The pipeline tag of the model (e.g. text-generation).
    """
    pipeline_tag = String()

    """
    The provider slug. Filter with a comma-separated list of providers.
    """
    provider = String(is_searchable=True)

    """
    The provider display name.
    """
    provider_name = String()

    """
    When the model was first published upstream.
    """
    release_date = Datetime()

    """
    When the model is or was retired by its provider.
    """
    retirement_date = Datetime()

    """
    Risk assessment scores.
    """
    risk_assessment = Json()

    """
    Whether the model's risk assessment is complete.
    """
    risk_assessment_complete = Boolean(is_searchable=True)

    """
    The model's identifier at its source, e.g. a Hugging Face repository ID.
    """
    source_id = String()

    """
    URL of the model at its source.
    """
    source_url = String()

    """
    Tasks the model supports.
    """
    tasks = Json()

    """
    Filter: Models last updated after this timestamp.
    """
    last_updated_after = Datetime(is_searchable=True, is_temporary=True)

    """
    Filter: Models matching this name.
    """
    model_name = String(is_searchable=True, is_temporary=True)

    """
    Include the total count in the response metadata.
    """
    meta_count = Select(allowed_values=["with"], is_searchable=True, is_temporary=True)
