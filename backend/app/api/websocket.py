"""WebSocket endpoint for live experiment progress."""

from __future__ import annotations

import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.api.experiments import get_experiment_progress

router = APIRouter(tags=["websocket"])


class ConnectionManager:
    """Manages WebSocket connections for experiment progress."""

    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, experiment_id: int):
        await websocket.accept()
        if experiment_id not in self.active_connections:
            self.active_connections[experiment_id] = []
        self.active_connections[experiment_id].append(websocket)

    def disconnect(self, websocket: WebSocket, experiment_id: int):
        if experiment_id in self.active_connections:
            self.active_connections[experiment_id] = [
                ws
                for ws in self.active_connections[experiment_id]
                if ws != websocket
            ]
            if not self.active_connections[experiment_id]:
                del self.active_connections[experiment_id]

    async def broadcast(self, experiment_id: int, message: dict):
        if experiment_id in self.active_connections:
            data = json.dumps(message, default=str)
            dead = []
            for ws in self.active_connections[experiment_id]:
                try:
                    await ws.send_text(data)
                except Exception:
                    dead.append(ws)
            for ws in dead:
                self.disconnect(ws, experiment_id)


manager = ConnectionManager()


@router.websocket("/ws/experiments/{experiment_id}")
async def experiment_ws(websocket: WebSocket, experiment_id: int):
    """WebSocket that polls experiment progress and sends updates."""
    await manager.connect(websocket, experiment_id)
    try:
        last_step = -1
        while True:
            # Check for progress updates
            progress = get_experiment_progress(experiment_id)
            if progress:
                current_step = progress.get("step", 0)
                if current_step != last_step:
                    await websocket.send_text(
                        json.dumps(
                            {"experiment_id": experiment_id, **progress},
                            default=str,
                        )
                    )
                    last_step = current_step

                # Check if experiment is done
                budget = progress.get("budget", 0)
                if current_step >= budget and budget > 0:
                    await websocket.send_text(
                        json.dumps(
                            {
                                "experiment_id": experiment_id,
                                "stage": "completed",
                                "step": current_step,
                                "budget": budget,
                            }
                        )
                    )
                    break
            else:
                # No progress info available - experiment may not have started
                # or may have finished
                await websocket.send_text(
                    json.dumps(
                        {
                            "experiment_id": experiment_id,
                            "stage": "waiting",
                            "message": "No active experiment progress",
                        }
                    )
                )

            # Poll interval
            await asyncio.sleep(0.5)

            # Check for client messages (ping/close)
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=0.1)
                if data == "close":
                    break
            except asyncio.TimeoutError:
                pass

    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(websocket, experiment_id)
