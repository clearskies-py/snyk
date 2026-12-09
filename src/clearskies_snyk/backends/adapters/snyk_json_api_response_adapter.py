"""Snyk-specific JSON:API response adapter."""

from __future__ import annotations

from typing import Any

from clearskies.backends.adapters import JsonApiResponseAdapter


class SnykJsonApiResponseAdapter(JsonApiResponseAdapter):
    """
    JSON:API response adapter for the Snyk REST API.

    Extends :class:`~clearskies.backends.adapters.JsonApiResponseAdapter` to
    additionally promote relationship IDs into flat ``{name}_id`` fields.

    The stock adapter intentionally drops ``relationships`` because they are
    not part of the column-mapping layer.  The Snyk REST API uses relationships
    to express foreign keys, so we need to pull them out:

    ```json
    {
        "data": [{
            "id": "proj-1",
            "type": "project",
            "attributes": {"name": "my-repo"},
            "relationships": {
                "organization": {"data": {"id": "org-abc", "type": "org"}}
            }
        }]
    }
    ```

    becomes:

    ```python
    {"id": "proj-1", "type": "project", "name": "my-repo", "org_id": "org-abc"}
    ```

    The ``_RELATIONSHIP_NAME_MAP`` maps Snyk relationship names to the model
    column prefix used for the ``_id`` field (e.g. ``"organization"`` →
    ``"org"`` so the field becomes ``"org_id"`` not ``"organization_id"``).
    """

    _RELATIONSHIP_NAME_MAP: dict[str, str] = {
        "organization": "org",
    }

    """
    Key under which each relationship's data block is handed to ``SnykBackend.map_to_model``.

    The adapter can't see the model columns, so it doesn't decide where this data ends up;
    the backend merges it into the record only where that is safe (see ``SnykBackend.map_to_model``).
    """
    RELATIONSHIP_DATA_KEY = "_relationship_data"

    def extract_records(self, response_data: Any) -> list[dict[str, Any]] | None:
        """
        Return a flattened list of records from a JSON:API ``data`` envelope.

        Handles all JSON:API data shapes:
        - ``{"data": [...]}`` → flattened list
        - ``{"data": {...}}`` → single-element list (for ``find()`` calls)
        - ``{"data": null}``  → empty list
        - no ``data`` key → empty list (e.g. ``{"meta": {"count": 3}}`` from ``meta_count=only``;
          the count is read from ``meta.count`` by the count adapter)

        Returns ``None`` for non-dict responses.
        """
        if not isinstance(response_data, dict):
            return None
        data = response_data.get("data")
        if data is None:
            return []
        if isinstance(data, list):
            return [self._normalize_record(item) for item in data]
        if isinstance(data, dict):
            return [self._normalize_record(data)]
        return None

    def _normalize_record(self, data_block: dict[str, Any]) -> dict[str, Any]:
        """
        Flatten JSON:API resource object and extract relationship data.

        For every to-one relationship this sets ``{name}_id`` and ``{type}_id`` (without overwriting
        attributes), and collects ``{"id", "type", **attributes}`` per relationship under
        ``RELATIONSHIP_DATA_KEY``.  The raw ``relationships`` block is kept as well.
        """
        normalized = super()._normalize_record(data_block)

        relationships = data_block.get("relationships", {})
        if not isinstance(relationships, dict):
            return normalized

        relationship_data: dict[str, dict[str, Any]] = {}
        for rel_name, rel_data in relationships.items():
            if not isinstance(rel_data, dict):
                continue
            rel_inner = rel_data.get("data", {})
            if not (isinstance(rel_inner, dict) and "id" in rel_inner):
                continue
            mapped = self._RELATIONSHIP_NAME_MAP.get(str(rel_name), str(rel_name))
            normalized[f"{mapped}_id"] = rel_inner["id"]
            rel_type = rel_inner.get("type")
            if isinstance(rel_type, str) and rel_type:
                normalized.setdefault(f"{rel_type}_id", rel_inner["id"])
            attributes = rel_inner.get("attributes")
            relationship_data[mapped] = {
                "id": rel_inner["id"],
                "type": rel_type,
                **(attributes if isinstance(attributes, dict) else {}),
            }

        normalized.setdefault("relationships", relationships)
        if relationship_data:
            normalized[self.RELATIONSHIP_DATA_KEY] = relationship_data
        return normalized
