import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ResearchMemoryNode(Base):
    __tablename__ = "research_memory_nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    node_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # experiment, pattern, anti_pattern
    content: Mapped[str] = mapped_column(Text, nullable=False)  # JSON
    confidence: Mapped[float] = mapped_column(Float, default=0.5)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class ResearchMemoryEdge(Base):
    __tablename__ = "research_memory_edges"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("research_memory_nodes.id"), nullable=False
    )
    target_id: Mapped[int] = mapped_column(
        ForeignKey("research_memory_nodes.id"), nullable=False
    )
    edge_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # transferability, contradiction, dependency
    weight: Mapped[float] = mapped_column(Float, default=1.0)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
