"""Request-level tests for the v1 backends, sent through the real model flow."""

from typing import Any
from unittest.mock import MagicMock

from clearskies.authentication import Public
from clearskies.di import Di

from clearskies_snyk.models.v1 import (
    SnykDependency,
    SnykGitHubImport,
    SnykGroupSettings,
    SnykGroupTag,
    SnykIntegration,
    SnykIntegrationSetting,
    SnykLicense,
    SnykWebhook,
)


def response(body: Any, headers: dict[str, str] | None = None) -> MagicMock:
    mock = MagicMock(ok=True, status_code=200, headers=headers or {}, content=b"x" if body is not None else b"")
    mock.json.return_value = body
    return mock


def build(model_class: type, *responses: MagicMock) -> tuple[Any, MagicMock]:
    requests = MagicMock()
    requests.request.side_effect = list(responses)
    di = Di()
    di.add_binding("requests", requests)
    di.add_binding("snyk_auth", Public())
    return di.build(model_class, cache=False), requests


def test_import_create_sends_camel_case_body() -> None:
    location = "/org/o-1/integrations/i-1/import/job-1"
    model, requests = build(SnykGitHubImport, response(None, {"Location": location}))

    model.create(
        {
            "org_id": "o-1",
            "integration_id": "i-1",
            "target": {"owner": "example-org", "name": "repo", "branch": "main"},
            "exclusion_globs": "tests",
        }
    )

    assert requests.request.call_args.kwargs["json"] == {
        "target": {"owner": "example-org", "name": "repo", "branch": "main"},
        "exclusionGlobs": "tests",
    }


def test_update_uses_put_and_camel_case() -> None:
    model, requests = build(SnykGroupSettings, response({"sessionLength": 60}))
    settings = model.model({"group_id": "g-1", "session_length": 50})

    settings.save({"session_length": 60})

    call = requests.request.call_args
    assert call.args[0] == "PUT"
    assert call.args[1] == "https://api.snyk.io/v1/group/g-1/settings"
    assert call.kwargs["json"] == {"sessionLength": 60}


def test_update_reverses_api_to_model_map() -> None:
    model, requests = build(SnykIntegration, response({"id": "i-1", "type": "github"}))
    integration = model.model({"id": "i-1", "org_id": "o-1", "integration_type": "github"})

    integration.save({"integration_type": "github", "credentials": {"token": "REPLACE_ME"}})

    call = requests.request.call_args
    assert call.args[1] == "https://api.snyk.io/v1/org/o-1/integrations/i-1"
    assert call.kwargs["json"] == {"type": "github", "credentials": {"token": "REPLACE_ME"}}


def test_dependencies_list_uses_post_and_follows_total() -> None:
    page_1 = response({"results": [{"id": "a@1"}, {"id": "b@1"}], "total": 3})
    page_2 = response({"results": [{"id": "c@1"}], "total": 3})
    # Without a limit the page size is unknown, so a short last page costs one extra (empty) request.
    page_3 = response({"results": [], "total": 3})
    model, requests = build(SnykDependency, page_1, page_2, page_3)

    dependencies = model.where("org_id=o-1").paginate_all()

    assert [d.id for d in dependencies] == ["a@1", "b@1", "c@1"]
    assert [c.args[0] for c in requests.request.call_args_list] == ["POST", "POST", "POST"]
    assert requests.request.call_args_list[0].kwargs["json"] == {"filters": {}}
    assert "page=2" in requests.request.call_args_list[1].args[1]


def test_paginate_all_on_unpaginated_endpoint_makes_one_request() -> None:
    body = {"results": [{"id": "w-1", "url": "https://example.com/hook"}], "total": 1}
    model, requests = build(SnykWebhook, response(body), response(body))

    webhooks = model.where("org_id=o-1").paginate_all()

    assert [w.id for w in webhooks] == ["w-1"]
    assert requests.request.call_count == 1


def test_post_list_sends_filters_body() -> None:
    model, requests = build(SnykLicense, response({"results": [{"id": "MIT"}], "total": 1}))

    assert [license.id for license in model.where("org_id=o-1")] == ["MIT"]
    call = requests.request.call_args
    assert call.args[0] == "POST"
    assert call.kwargs["json"] == {"filters": {}}


def test_group_tags_follow_link_header_without_limit() -> None:
    page_1 = response({"tags": [{"key": "env", "value": "prod"}]})
    page_1.links = {"next": {"url": "https://api.snyk.io/v1/group/g-1/tags?page=2", "rel": "next"}}
    page_2 = response({"tags": [{"key": "env", "value": "dev"}]})
    page_2.links = {}
    model, requests = build(SnykGroupTag, page_1, page_2)

    tags = model.where("group_id=g-1").paginate_all()

    assert [tag.value for tag in tags] == ["prod", "dev"]
    assert requests.request.call_count == 2


def test_limit_on_unpaginated_endpoint_makes_one_request() -> None:
    body = {"results": [{"id": "w-1", "url": "https://example.com/hook"}], "total": 1}
    model, requests = build(SnykWebhook, response(body), response(body))

    assert [w.id for w in model.where("org_id=o-1").limit(1).paginate_all()] == ["w-1"]
    assert requests.request.call_count == 1


def test_integration_settings_keep_scm_acronym() -> None:
    model, requests = build(SnykIntegrationSetting, response({"dockerfileSCMEnabled": True}))
    settings = model.model({"org_id": "o-1", "integration_id": "i-1"})

    settings.save({"dockerfile_scm_enabled": 1})

    call = requests.request.call_args
    assert call.args[1] == "https://api.snyk.io/v1/org/o-1/integrations/i-1/settings"
    assert call.kwargs["json"] == {"dockerfileSCMEnabled": 1}
