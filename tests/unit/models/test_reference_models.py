"""
Tests for reference models.

The reference classes load model classes lazily to avoid circular imports.  Each ``SnykXReference``
must return the exported ``SnykX`` model (from ``clearskies_snyk.models`` or ``clearskies_snyk.models.v1``).
"""

from __future__ import annotations

import pytest

from clearskies_snyk import models
from clearskies_snyk.models import references, v1


@pytest.mark.parametrize("reference_name", references.__all__)
def test_reference_returns_its_model(reference_name: str) -> None:
    model_name = reference_name.removesuffix("Reference")
    expected = getattr(models, model_name, None) or getattr(v1, model_name)

    assert getattr(references, reference_name)().get_model_class() is expected
