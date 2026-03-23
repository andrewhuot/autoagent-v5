"""Tests for API endpoints."""

from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import AsyncClient


@pytest.mark.asyncio
class TestHealthEndpoint:
    async def test_health(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"


@pytest.mark.asyncio
class TestTreesAPI:
    async def test_create_tree(self, client: AsyncClient):
        response = await client.post(
            "/api/trees",
            json={"name": "Test Tree", "description": "A test tree"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Tree"
        assert data["description"] == "A test tree"
        assert "id" in data

    async def test_list_trees(self, client: AsyncClient):
        await client.post("/api/trees", json={"name": "Tree 1"})
        await client.post("/api/trees", json={"name": "Tree 2"})

        response = await client.get("/api/trees")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2

    async def test_get_tree(self, client: AsyncClient):
        create_resp = await client.post("/api/trees", json={"name": "Get Me"})
        tree_id = create_resp.json()["id"]

        response = await client.get(f"/api/trees/{tree_id}")
        assert response.status_code == 200
        assert response.json()["name"] == "Get Me"

    async def test_get_tree_not_found(self, client: AsyncClient):
        response = await client.get("/api/trees/99999")
        assert response.status_code == 404

    async def test_update_tree(self, client: AsyncClient):
        create_resp = await client.post("/api/trees", json={"name": "Old Name"})
        tree_id = create_resp.json()["id"]

        response = await client.patch(
            f"/api/trees/{tree_id}", json={"name": "New Name"}
        )
        assert response.status_code == 200
        assert response.json()["name"] == "New Name"

    async def test_delete_tree(self, client: AsyncClient):
        create_resp = await client.post("/api/trees", json={"name": "Delete Me"})
        tree_id = create_resp.json()["id"]

        response = await client.delete(f"/api/trees/{tree_id}")
        assert response.status_code == 204

        get_resp = await client.get(f"/api/trees/{tree_id}")
        assert get_resp.status_code == 404


@pytest.mark.asyncio
class TestNodesAPI:
    async def test_create_node(self, client: AsyncClient):
        tree_resp = await client.post("/api/trees", json={"name": "Node Tree"})
        tree_id = tree_resp.json()["id"]

        response = await client.post(
            f"/api/trees/{tree_id}/nodes",
            json={
                "name": "Root Agent",
                "role": "orchestrator",
                "agent_type": "llm",
                "config": {"model": "gpt-4"},
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Root Agent"
        assert data["config"]["model"] == "gpt-4"

    async def test_create_child_node(self, client: AsyncClient):
        tree_resp = await client.post("/api/trees", json={"name": "Parent Tree"})
        tree_id = tree_resp.json()["id"]

        parent_resp = await client.post(
            f"/api/trees/{tree_id}/nodes",
            json={"name": "Parent", "role": "orchestrator", "agent_type": "llm"},
        )
        parent_id = parent_resp.json()["id"]

        child_resp = await client.post(
            f"/api/trees/{tree_id}/nodes",
            json={
                "name": "Child",
                "role": "worker",
                "agent_type": "tool",
                "parent_id": parent_id,
            },
        )
        assert child_resp.status_code == 201
        assert child_resp.json()["parent_id"] == parent_id

    async def test_list_nodes(self, client: AsyncClient):
        tree_resp = await client.post("/api/trees", json={"name": "List Nodes"})
        tree_id = tree_resp.json()["id"]

        await client.post(
            f"/api/trees/{tree_id}/nodes",
            json={"name": "N1", "role": "a", "agent_type": "b"},
        )
        await client.post(
            f"/api/trees/{tree_id}/nodes",
            json={"name": "N2", "role": "a", "agent_type": "b"},
        )

        response = await client.get(f"/api/trees/{tree_id}/nodes")
        assert response.status_code == 200
        assert len(response.json()) == 2


@pytest.mark.asyncio
class TestExperimentsAPI:
    async def test_create_experiment(self, client: AsyncClient):
        tree_resp = await client.post("/api/trees", json={"name": "Exp Tree"})
        tree_id = tree_resp.json()["id"]

        response = await client.post(
            "/api/experiments",
            json={"tree_id": tree_id, "budget": 10},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "pending"
        assert data["budget"] == 10

    async def test_list_experiments(self, client: AsyncClient):
        tree_resp = await client.post("/api/trees", json={"name": "List Exp"})
        tree_id = tree_resp.json()["id"]

        await client.post("/api/experiments", json={"tree_id": tree_id, "budget": 5})

        response = await client.get("/api/experiments")
        assert response.status_code == 200
        assert len(response.json()) >= 1

    async def test_experiment_not_found(self, client: AsyncClient):
        response = await client.get("/api/experiments/99999/status")
        assert response.status_code == 404


@pytest.mark.asyncio
class TestConstraintsAPI:
    async def test_list_profiles(self, client: AsyncClient):
        response = await client.get("/api/constraints/profiles")
        assert response.status_code == 200
        profiles = response.json()
        assert len(profiles) == 3
        names = {p["profile_type"] for p in profiles}
        assert "strict" in names
        assert "low_latency" in names
        assert "balanced" in names

    async def test_check_feasible(self, client: AsyncClient):
        response = await client.post(
            "/api/constraints/check",
            json={
                "objectives": {
                    "safety": 0.96,
                    "latency": 100,
                    "quality": 0.95,
                    "cost": 0.2,
                },
                "profile": "strict",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["feasible"] is True

    async def test_check_infeasible(self, client: AsyncClient):
        response = await client.post(
            "/api/constraints/check",
            json={
                "objectives": {"safety": 0.5, "latency": 500},
                "profile": "strict",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["feasible"] is False
        assert len(data["violations"]) > 0

    async def test_check_invalid_profile(self, client: AsyncClient):
        response = await client.post(
            "/api/constraints/check",
            json={"objectives": {"safety": 0.9}, "profile": "nonexistent"},
        )
        assert response.status_code == 400


@pytest.mark.asyncio
class TestDashboardAPI:
    async def test_briefing(self, client: AsyncClient):
        response = await client.get("/api/dashboard/briefing")
        assert response.status_code == 200
        data = response.json()
        assert "total_trees" in data
        assert "total_experiments" in data
        assert "recent_experiments" in data

    async def test_stats(self, client: AsyncClient):
        response = await client.get("/api/dashboard/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_trees" in data
        assert "total_candidates" in data
        assert "operator_performance" in data


@pytest.mark.asyncio
class TestDeploymentsAPI:
    async def test_list_deployments(self, client: AsyncClient):
        response = await client.get("/api/deployments")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
