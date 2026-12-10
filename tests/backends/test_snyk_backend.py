"""Tests for the Snyk backend."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from clearskies_snyk.backends import SnykBackend


class TestSnykBackend(unittest.TestCase):
    """Tests for SnykBackend."""

    def test_backend_initialization(self) -> None:
        """Test that the backend initializes with correct defaults."""
        backend = SnykBackend()
        assert backend.base_url == "https://api.snyk.io/rest/"
        assert backend.api_version == "2026-03-25"
        assert backend.api_casing == "snake_case"
        assert backend.pagination_parameter_name == "starting_after"
        assert backend.limit_parameter_name == "limit"

    def test_backend_custom_initialization(self) -> None:
        """Test that the backend can be initialized with custom values."""
        backend = SnykBackend(
            base_url="https://custom.snyk.io/rest/",
            api_version="2025-01-01",
        )
        assert backend.base_url == "https://custom.snyk.io/rest/"
        assert backend.api_version == "2025-01-01"

    def test_headers_config(self) -> None:
        """Test that headers include the correct Accept header."""
        backend = SnykBackend()
        assert backend.headers["Accept"] == "application/vnd.api+json"

    def test_response_adapter_is_snyk_json_api(self) -> None:
        """Backend defaults to SnykJsonApiResponseAdapter."""
        from clearskies_snyk.backends.adapters import SnykJsonApiResponseAdapter

        backend = SnykBackend()
        assert isinstance(backend.response_adapter, SnykJsonApiResponseAdapter)

    def test_pagination_adapter_is_snyk_cursor(self) -> None:
        """Backend defaults to SnykCursorPaginationAdapter."""
        from clearskies_snyk.backends.adapters import SnykCursorPaginationAdapter

        backend = SnykBackend()
        assert isinstance(backend.pagination_adapter, SnykCursorPaginationAdapter)

    def test_url_adapter_is_snyk_version(self) -> None:
        """Backend defaults to SnykVersionUrlAdapter."""
        from clearskies_snyk.backends.adapters import SnykVersionUrlAdapter

        backend = SnykBackend()
        assert isinstance(backend.url_adapter, SnykVersionUrlAdapter)

    def test_url_adapter_carries_api_version(self) -> None:
        """SnykVersionUrlAdapter is initialised with the backend's api_version."""
        from clearskies_snyk.backends.adapters import SnykVersionUrlAdapter

        backend = SnykBackend(api_version="2025-01-01")
        assert isinstance(backend.url_adapter, SnykVersionUrlAdapter)
        assert backend.url_adapter.api_version == "2025-01-01"

    def test_count_adapter_is_body_count(self) -> None:
        """Backend defaults to BodyCountAdapter targeting meta.count."""
        from clearskies.backends.adapters import BodyCountAdapter

        backend = SnykBackend()
        assert isinstance(backend.count_adapter, BodyCountAdapter)
        assert backend.count_adapter.count_path == "meta.count"

    def test_get_next_page_data_from_response(self) -> None:
        """Pagination is delegated to SnykCursorPaginationAdapter."""
        backend = SnykBackend()
        mock_query = MagicMock()
        mock_response = MagicMock()
        mock_response.content = b'{"links": {"next": "/rest/orgs?starting_after=abc123&version=2024-10-15"}}'
        mock_response.json.return_value = {"links": {"next": "/rest/orgs?starting_after=abc123&version=2024-10-15"}}

        result = backend.get_next_page_data_from_response(mock_query, mock_response)
        assert result["starting_after"] == "abc123"

    def test_get_next_page_data_no_next_page(self) -> None:
        """Empty links.next returns no pagination data."""
        backend = SnykBackend()
        mock_query = MagicMock()
        mock_response = MagicMock()
        mock_response.content = b'{"links": {}}'
        mock_response.json.return_value = {"links": {}}

        result = backend.get_next_page_data_from_response(mock_query, mock_response)
        assert "starting_after" not in result

    def test_pagination_to_request_parameters_adds_version(self) -> None:
        """Test that pagination_to_request_parameters adds the version parameter."""
        backend = SnykBackend()
        mock_query = MagicMock()
        mock_query.pagination_data = {}
        mock_query.limit = None
        mock_query.offset = None

        url_params, body_params = backend.pagination_to_request_parameters(mock_query)

        assert "version" in url_params
        assert url_params["version"] == "2026-03-25"


class TestSnykBackendCount(unittest.TestCase):
    """Tests for SnykBackend.count()."""

    def _make_backend_and_mock_request(self, response_json: dict) -> tuple:
        backend = SnykBackend()
        mock_response = MagicMock()
        mock_response.ok = True
        mock_response.content = b"x"
        mock_response.json.return_value = response_json
        mock_query = MagicMock()
        mock_query.conditions = []
        mock_query.pagination = {}
        mock_query.limit = None
        mock_query.sorts = []
        mock_query.joins = []
        mock_query.group_by = []
        mock_query.selects = []
        mock_query.model_class.destination_name.return_value = "orgs/org-123/targets"
        mock_query.model_class.id_column_name = "id"
        # map_records_response calls get_columns() for strict-mode column matching;
        # provide a minimal dict so the probe succeeds.
        mock_query.model_class.get_columns.return_value = {"id": MagicMock()}
        return backend, mock_response, mock_query

    def test_count_returns_count_query_result(self) -> None:
        """count() returns a CountQueryResult with the value from meta.count."""
        from clearskies.query.result import CountQueryResult

        backend, mock_response, mock_query = self._make_backend_and_mock_request({"data": [], "meta": {"count": 7}})
        with (
            patch.object(backend, "execute_request", return_value=mock_response),
            patch.object(
                backend, "build_records_request", return_value=("https://api.snyk.io/rest/orgs", "GET", {}, {})
            ),
        ):
            result = backend.count(mock_query)

        assert isinstance(result, CountQueryResult)
        assert result.count == 7

    def test_count_with_meta_only_response(self) -> None:
        """count() works when Snyk returns only meta.count and no data key (e.g. meta_count=only)."""
        backend, mock_response, mock_query = self._make_backend_and_mock_request({"meta": {"count": 3}})
        with (
            patch.object(backend, "execute_request", return_value=mock_response),
            patch.object(
                backend, "build_records_request", return_value=("https://api.snyk.io/rest/orgs", "GET", {}, {})
            ),
        ):
            result = backend.count(mock_query)

        assert result.count == 3

    def test_count_appends_count_true_to_url(self) -> None:
        """SnykTarget.get_final_query injects a count=true condition."""
        from clearskies_snyk.models.snyk_target import SnykTarget

        target = SnykTarget()
        query = target.get_final_query()
        condition_columns = [c.column_name for c in query.conditions]
        assert "count" in condition_columns

    def test_count_raises_when_meta_count_absent(self) -> None:
        """count() raises ValueError when the endpoint doesn't return meta.count."""
        backend, mock_response, mock_query = self._make_backend_and_mock_request({"data": []})
        with patch.object(backend, "execute_request", return_value=mock_response):
            with self.assertRaises(ValueError, msg="meta.count"):
                backend.count(mock_query)

    def test_can_count_only_on_models_whose_endpoint_returns_a_count(self) -> None:
        """Counting is off by default; targets and projects turn it on because their endpoints return meta.count."""
        from clearskies_snyk.models import SnykOrg, SnykProject, SnykTarget

        assert SnykBackend().can_count is False
        assert SnykOrg.backend.can_count is False
        assert SnykTarget.backend.can_count is True
        assert SnykProject.backend.can_count is True

    def test_records_populates_total_count_from_meta(self) -> None:
        """records() sets total_count when meta.count is present in the response."""
        backend, mock_response, mock_query = self._make_backend_and_mock_request({"data": [], "meta": {"count": 42}})
        with (
            patch.object(backend, "execute_request", return_value=mock_response),
            patch.object(
                backend, "build_records_request", return_value=("https://api.snyk.io/rest/orgs", "GET", {}, {})
            ),
        ):
            result = backend.records(mock_query)

        assert result.total_count == 42
        assert result.can_count is True

    def test_records_total_count_none_when_meta_absent(self) -> None:
        """records() leaves total_count as None when meta.count is absent."""
        backend, mock_response, mock_query = self._make_backend_and_mock_request({"data": []})
        with (
            patch.object(backend, "execute_request", return_value=mock_response),
            patch.object(
                backend, "build_records_request", return_value=("https://api.snyk.io/rest/orgs", "GET", {}, {})
            ),
        ):
            result = backend.records(mock_query)

        assert result.total_count is None
        assert result.can_count is False


class TestSnykBackendBooleanParams(unittest.TestCase):
    """Boolean query params must be serialised as true/false, not 1/0."""

    def test_boolean_condition_serialised_as_true_false(self) -> None:
        """conditions_to_request_parameters converts 1/0 to true/false for Boolean columns."""
        from clearskies.columns import Boolean
        from clearskies.query import Condition, Query

        backend = SnykBackend()

        mock_model = MagicMock()
        mock_model.id_column_name = "id"
        mock_model.destination_name.return_value = "orgs/org-123/targets"
        bool_col = MagicMock(spec=Boolean)
        bool_col.__class__ = Boolean
        mock_model.get_columns.return_value = {"exclude_empty": bool_col}

        mock_query = MagicMock(spec=Query)
        mock_query.model_class = mock_model
        mock_query.conditions = [Condition("exclude_empty=1")]

        _, url_params, _ = backend.conditions_to_request_parameters(mock_query, [])
        assert url_params.get("exclude_empty") == "true"

    def test_boolean_false_serialised_as_false(self) -> None:
        """Boolean value 0 is serialised as 'false'."""
        from clearskies.columns import Boolean
        from clearskies.query import Condition, Query

        backend = SnykBackend()

        mock_model = MagicMock()
        mock_model.id_column_name = "id"
        mock_model.destination_name.return_value = "orgs/org-123/targets"
        bool_col = MagicMock(spec=Boolean)
        bool_col.__class__ = Boolean
        mock_model.get_columns.return_value = {"exclude_empty": bool_col}

        mock_query = MagicMock(spec=Query)
        mock_query.model_class = mock_model
        mock_query.conditions = [Condition("exclude_empty=0")]

        _, url_params, _ = backend.conditions_to_request_parameters(mock_query, [])
        assert url_params.get("exclude_empty") == "false"


if __name__ == "__main__":
    unittest.main()
