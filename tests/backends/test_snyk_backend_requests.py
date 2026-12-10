"""Request-level tests for SnykBackend, sent through the real model and endpoint flow."""

from typing import Any
from unittest.mock import MagicMock

import clearskies
from clearskies.authentication import Public
from clearskies.di import Di

from clearskies_snyk.backends import SnykBackend
from clearskies_snyk.models import SnykOrg, SnykProject, SnykSlackProjectNotificationSettings


def response(body: dict[str, Any]) -> MagicMock:
    mock = MagicMock(ok=True, status_code=200, headers={}, content=b"x")
    mock.json.return_value = body
    return mock


def fake_requests(*bodies: dict[str, Any]) -> MagicMock:
    requests = MagicMock()
    requests.request.side_effect = [response(body) for body in bodies]
    return requests


def build(model_class: type, *bodies: dict[str, Any]) -> tuple[Any, MagicMock]:
    requests = fake_requests(*bodies)
    di = Di()
    di.add_binding("requests", requests)
    di.add_binding("snyk_auth", Public())
    return di.build(model_class, cache=False), requests


def test_update_of_loaded_record_needs_no_routing_ids_in_save_data() -> None:
    model, requests = build(SnykProject, {"data": {"id": "p-1", "type": "project", "attributes": {}}})
    project = model.model({"id": "p-1", "org_id": "o-1"})

    project.save({"lifecycle": ["production"]})

    call = requests.request.call_args
    assert call.args[0] == "PATCH"
    assert call.args[1].startswith("https://api.snyk.io/rest/orgs/o-1/projects/p-1?")
    # The project PATCH schema requires a relationships member.
    assert call.kwargs["json"] == {
        "data": {"attributes": {"lifecycle": ["production"]}, "id": "p-1", "type": "project", "relationships": {}}
    }


def test_update_keeps_attributes_ending_in_id() -> None:
    model, requests = build(
        SnykSlackProjectNotificationSettings, {"data": {"id": "p-1", "type": "slack", "attributes": {}}}
    )
    settings = model.model({"id": "p-1", "org_id": "o-1", "bot_id": "b-1"})

    settings.save({"target_channel_id": "slack://channel?team=T1&id=C1"})

    # The Slack PATCH schema has additionalProperties: false, so no relationships member.
    assert requests.request.call_args.kwargs["json"] == {
        "data": {"attributes": {"target_channel_id": "slack://channel?team=T1&id=C1"}, "id": "p-1", "type": "slack"}
    }


def test_list_endpoint_on_model_without_count_makes_one_request() -> None:
    requests = fake_requests({"data": [{"id": "o-1", "type": "org", "attributes": {"name": "Org"}}], "links": {}})
    context = clearskies.contexts.Context(
        clearskies.endpoints.List(
            model_class=SnykOrg,
            readable_column_names=["id", "name"],
            sortable_column_names=["name"],
            default_sort_column_name=None,
        ),
        bindings={"requests": requests, "snyk_auth": Public()},
    )

    status_code, result, _ = context()

    assert status_code == 200
    assert [org["id"] for org in result["data"]] == ["o-1"]
    assert requests.request.call_count == 1


def test_project_count_asks_for_meta_count_only() -> None:
    model, requests = build(SnykProject, {"meta": {"count": 12}})

    assert len(model.where("org_id=o-1")) == 12
    assert "meta_count=only" in requests.request.call_args.args[1]


def test_header_overrides_are_used() -> None:
    backend = SnykBackend(update_headers={"X-Update": "1"}, record_headers={"X-Records": "1"})

    assert backend.get_update_headers() == {"X-Update": "1"}
    assert backend.get_record_headers() == {"X-Records": "1"}
    assert backend.get_create_headers() == backend.headers
