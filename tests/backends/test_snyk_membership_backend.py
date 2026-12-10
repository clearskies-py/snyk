"""Tests for SnykMembershipBackend request bodies, sent through the real model save flow."""

from typing import Any
from unittest.mock import MagicMock

from clearskies.authentication import Public
from clearskies.di import Di

from clearskies_snyk.models import SnykGroupMembership, SnykOrgMembership, SnykTenantMembership


def build(model_class: type, response_data: dict[str, Any]) -> tuple[Any, MagicMock]:
    response = MagicMock(ok=True, status_code=200, headers={}, content=b"{}")
    response.json.return_value = response_data
    requests = MagicMock()
    requests.request.return_value = response
    di = Di()
    di.add_binding("requests", requests)
    di.add_binding("snyk_auth", Public())
    return di.build(model_class, cache=False), requests


def sent(requests: MagicMock) -> tuple[str, str, dict[str, Any]]:
    call = requests.request.call_args
    return call.args[0], call.args[1], call.kwargs["json"]


def membership_response(type_: str) -> dict[str, Any]:
    return {"data": {"id": "m-1", "type": type_, "attributes": {}}}


def test_create_org_membership_sends_org_relationships() -> None:
    model, requests = build(SnykOrgMembership, membership_response("org_membership"))

    model.create({"org_id": "o-1", "user_id": "u-1", "role_id": "r-1"})

    method, url, body = sent(requests)
    assert method == "POST"
    assert url.startswith("https://api.snyk.io/rest/orgs/o-1/memberships?")
    assert body == {
        "data": {
            "type": "org_membership",
            "relationships": {
                "user": {"data": {"id": "u-1", "type": "user"}},
                "role": {"data": {"id": "r-1", "type": "org_role"}},
                "org": {"data": {"id": "o-1", "type": "org"}},
            },
        }
    }


def test_create_group_membership_sends_group_relationships() -> None:
    model, requests = build(SnykGroupMembership, membership_response("group_membership"))

    model.create({"group_id": "g-1", "user_id": "u-1", "role_id": "r-1"})

    _, url, body = sent(requests)
    assert url.startswith("https://api.snyk.io/rest/groups/g-1/memberships?")
    assert body["data"]["type"] == "group_membership"
    assert body["data"]["relationships"]["role"] == {"data": {"id": "r-1", "type": "group_role"}}
    assert body["data"]["relationships"]["group"] == {"data": {"id": "g-1", "type": "group"}}


def test_update_org_membership_role_uses_org_types() -> None:
    model, requests = build(SnykOrgMembership, membership_response("org_membership"))
    membership = model.model({"id": "m-1", "org_id": "o-1", "user_id": "u-1", "role_id": "r-1"})

    membership.save({"role_id": "r-2"})

    method, url, body = sent(requests)
    assert method == "PATCH"
    assert url.startswith("https://api.snyk.io/rest/orgs/o-1/memberships/m-1?")
    assert body == {
        "data": {
            "type": "org_membership",
            "id": "m-1",
            "attributes": {},
            "relationships": {"role": {"data": {"id": "r-2", "type": "org_role"}}},
        }
    }


def test_update_with_empty_204_response_keeps_parent_and_new_role() -> None:
    model, requests = build(SnykOrgMembership, {})
    requests.request.return_value.content = b""
    membership = model.model({"id": "m-1", "org_id": "o-1", "user_id": "u-1", "role_id": "r-1"})

    membership.save({"role_id": "r-2"})

    assert membership.role_id == "r-2"
    assert membership.org_id == "o-1"


def test_tenant_membership_reads_role_id_from_relationships() -> None:
    model, _ = build(
        SnykTenantMembership,
        {
            "data": [
                {
                    "id": "m-1",
                    "type": "tenant_membership",
                    "attributes": {"created_at": "2026-01-01T00:00:00Z"},
                    "relationships": {
                        "role": {"data": {"id": "r-1", "type": "tenant_role"}},
                        "tenant": {"data": {"id": "t-1", "type": "tenant"}},
                        "user": {"data": {"id": "u-1", "type": "user"}},
                    },
                }
            ],
            "links": {},
        },
    )

    membership = model.where("tenant_id=t-1").first()

    assert membership.role_id == "r-1"


def test_update_tenant_membership_role_sends_required_relationship() -> None:
    model, requests = build(SnykTenantMembership, {})
    requests.request.return_value.content = b""
    membership = model.model({"id": "m-1", "tenant_id": "t-1", "role_id": "r-1"})

    membership.save({"role_id": "r-2"})

    method, url, body = sent(requests)
    assert method == "PATCH"
    assert url.startswith("https://api.snyk.io/rest/tenants/t-1/memberships/m-1?")
    assert body == {
        "data": {
            "type": "tenant_membership",
            "id": "m-1",
            "attributes": {},
            "relationships": {"role": {"data": {"id": "r-2", "type": "tenant_role"}}},
        }
    }
