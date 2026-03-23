"""CRUD endpoints for agent trees and nodes."""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_session
from app.models.agent_tree import AgentNode, AgentTree
from app.schemas.api import (
    AgentNodeCreate,
    AgentNodeResponse,
    AgentTreeCreate,
    AgentTreeResponse,
    AgentTreeUpdate,
)

router = APIRouter(prefix="/api/trees", tags=["trees"])


@router.get("", response_model=list[AgentTreeResponse])
async def list_trees(session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(AgentTree).order_by(AgentTree.created_at.desc())
    )
    return result.scalars().all()


@router.post("", response_model=AgentTreeResponse, status_code=201)
async def create_tree(
    data: AgentTreeCreate,
    session: AsyncSession = Depends(get_session),
):
    tree = AgentTree(name=data.name, description=data.description)
    session.add(tree)
    await session.commit()
    await session.refresh(tree)
    return tree


@router.get("/{tree_id}", response_model=AgentTreeResponse)
async def get_tree(
    tree_id: int,
    session: AsyncSession = Depends(get_session),
):
    tree = await session.get(AgentTree, tree_id)
    if not tree:
        raise HTTPException(status_code=404, detail="Tree not found")
    return tree


@router.patch("/{tree_id}", response_model=AgentTreeResponse)
async def update_tree(
    tree_id: int,
    data: AgentTreeUpdate,
    session: AsyncSession = Depends(get_session),
):
    tree = await session.get(AgentTree, tree_id)
    if not tree:
        raise HTTPException(status_code=404, detail="Tree not found")
    if data.name is not None:
        tree.name = data.name
    if data.description is not None:
        tree.description = data.description
    await session.commit()
    await session.refresh(tree)
    return tree


@router.delete("/{tree_id}", status_code=204)
async def delete_tree(
    tree_id: int,
    session: AsyncSession = Depends(get_session),
):
    tree = await session.get(AgentTree, tree_id)
    if not tree:
        raise HTTPException(status_code=404, detail="Tree not found")
    await session.delete(tree)
    await session.commit()


# --- Node endpoints ---


@router.get("/{tree_id}/nodes", response_model=list[AgentNodeResponse])
async def list_nodes(
    tree_id: int,
    session: AsyncSession = Depends(get_session),
):
    tree = await session.get(AgentTree, tree_id)
    if not tree:
        raise HTTPException(status_code=404, detail="Tree not found")

    result = await session.execute(
        select(AgentNode).where(AgentNode.tree_id == tree_id)
    )
    nodes = result.scalars().all()
    # Parse JSON config for response
    response = []
    for node in nodes:
        node_dict = {
            "id": node.id,
            "tree_id": node.tree_id,
            "parent_id": node.parent_id,
            "name": node.name,
            "role": node.role,
            "agent_type": node.agent_type,
            "config": json.loads(node.config) if node.config else None,
            "position_x": node.position_x,
            "position_y": node.position_y,
        }
        response.append(node_dict)
    return response


@router.post("/{tree_id}/nodes", response_model=AgentNodeResponse, status_code=201)
async def create_node(
    tree_id: int,
    data: AgentNodeCreate,
    session: AsyncSession = Depends(get_session),
):
    tree = await session.get(AgentTree, tree_id)
    if not tree:
        raise HTTPException(status_code=404, detail="Tree not found")

    if data.parent_id is not None:
        parent = await session.get(AgentNode, data.parent_id)
        if not parent or parent.tree_id != tree_id:
            raise HTTPException(status_code=400, detail="Invalid parent_id")

    node = AgentNode(
        tree_id=tree_id,
        parent_id=data.parent_id,
        name=data.name,
        role=data.role,
        agent_type=data.agent_type,
        config=json.dumps(data.config) if data.config else None,
        position_x=data.position_x,
        position_y=data.position_y,
    )
    session.add(node)
    await session.commit()
    await session.refresh(node)

    return {
        "id": node.id,
        "tree_id": node.tree_id,
        "parent_id": node.parent_id,
        "name": node.name,
        "role": node.role,
        "agent_type": node.agent_type,
        "config": json.loads(node.config) if node.config else None,
        "position_x": node.position_x,
        "position_y": node.position_y,
    }
