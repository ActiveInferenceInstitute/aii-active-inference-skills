"""Evaluate route relevance and the precision of evidence and user constraints."""

import json
from pathlib import Path

import pytest

from aii_skills.catalog import Catalog
from aii_skills.routing import RouteFilters

CASES = Path(__file__).with_name("fixtures") / "routing.json"


def test_independent_routing_cases():
    catalog = Catalog()
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    assert len(cases) >= 40
    misses = []
    for case in cases:
        filters = RouteFilters(
            **{
                key: case[key]
                for key in ("kind", "pack", "audience", "minutes", "runtime")
                if key in case
            }
        )
        results = catalog.route(
            case["prompt"], case.get("category"), 3, filters=filters, explain=True
        )
        predictions = [item["match"].get("route_id", item["match"]["id"]) for item in results]
        if not case["expect"]:
            assert not predictions, (case["prompt"], predictions)
        elif not set(predictions).intersection(case["expect"]):
            misses.append((case["prompt"], predictions))
        for result in results:
            assert result["explanation"]["terms"]
            match = result["match"]
            if result["type"] == "repository":
                assert filters.allows(match)
            elif filters.uses_profile:
                assert match["routes"] and all(filters.allows(row) for row in match["routes"])
    assert len(misses) <= len(cases) // 10, misses


def test_route_evidence_stays_with_the_executed_profile():
    catalog = Catalog()
    qualified = catalog.show("ailm-offline-g2p")
    connected = catalog.show("ailm-connected-trace")
    assert qualified["qualification"] == "pass"
    assert qualified["evidence"] == ["ailm-public-quickstart"]
    assert qualified["revision"] == qualified["runs"][0]["revision"]
    assert connected["qualification"] == "reference"
    assert connected["runs"] == []

    profile = catalog.profiles_by_id["ailm-offline-g2p"]
    profile["revision"] = "0" * 40
    with pytest.raises(ValueError, match="evidence does not bind"):
        catalog.verify()
