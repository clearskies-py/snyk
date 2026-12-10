"""Reference to SnykTestComponentFinding model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from clearskies.model import ModelClassReference

if TYPE_CHECKING:
    from clearskies_snyk.models.snyk_test_component_finding import SnykTestComponentFinding


class SnykTestComponentFindingReference(ModelClassReference["SnykTestComponentFinding"]):
    """Reference to SnykTestComponentFinding model."""

    def get_model_class(self) -> type["SnykTestComponentFinding"]:
        """Return the model class this reference points to."""
        from clearskies_snyk.models import snyk_test_component_finding

        return snyk_test_component_finding.SnykTestComponentFinding
