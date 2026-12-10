"""
Tests for reference models.

The reference classes load model classes lazily to avoid circular imports.  Each ``SnykXReference``
must return the ``SnykX`` model.
"""

from __future__ import annotations

import pytest
from clearskies import Model

from clearskies_snyk.models import references


@pytest.mark.parametrize("reference_name", references.__all__)
def test_reference_returns_its_model(reference_name: str) -> None:
    model_class = getattr(references, reference_name)().get_model_class()

    assert issubclass(model_class, Model)
    assert model_class.__name__ == reference_name.removesuffix("Reference")
