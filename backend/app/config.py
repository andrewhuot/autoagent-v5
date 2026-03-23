from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    database_url: str = Field(
        default="sqlite+aiosqlite:///./autoagent.db",
        description="Async SQLAlchemy database URL",
    )
    cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        description="Allowed CORS origins",
    )
    debug: bool = Field(default=True, description="Debug mode")
    mcts_default_budget: int = Field(default=100, description="Default MCTS iterations")
    mcts_exploration_constant: float = Field(default=1.414, description="UCB1 C")
    mcts_max_depth: int = Field(default=10, description="Max MCTS tree depth")

    model_config = {"env_prefix": "AUTOAGENT_"}


settings = Settings()
