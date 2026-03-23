import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class AgentTree(Base):
    __tablename__ = "agent_trees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    nodes: Mapped[list["AgentNode"]] = relationship(
        back_populates="tree", cascade="all, delete-orphan"
    )


class AgentNode(Base):
    __tablename__ = "agent_nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tree_id: Mapped[int] = mapped_column(ForeignKey("agent_trees.id"), nullable=False)
    parent_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("agent_nodes.id"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(100), nullable=False)
    agent_type: Mapped[str] = mapped_column(String(100), nullable=False)
    config: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string
    position_x: Mapped[float] = mapped_column(Float, default=0.0)
    position_y: Mapped[float] = mapped_column(Float, default=0.0)

    tree: Mapped["AgentTree"] = relationship(back_populates="nodes")
    parent: Mapped[Optional["AgentNode"]] = relationship(
        back_populates="children",
        remote_side="AgentNode.id",
        foreign_keys="AgentNode.parent_id",
    )
    children: Mapped[list["AgentNode"]] = relationship(
        back_populates="parent",
        foreign_keys="AgentNode.parent_id",
    )
