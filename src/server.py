"""FastAPI server exposing the recommendation graph via CopilotKit."""

import os
from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI
from copilotkit.integrations.fastapi import add_fastapi_endpoint
from copilotkit import CopilotKitSDK, LangGraphAGUIAgent
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from .recommendation import recommendation_graph
from .setup import DATABASE_URL


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state._checkpointer_cm = AsyncPostgresSaver.from_conn_string(DATABASE_URL)
    checkpointer = await app.state._checkpointer_cm.__aenter__()
    await checkpointer.setup()

    graph = recommendation_graph.compile(checkpointer=checkpointer)

    sdk = CopilotKitSDK(
        agents=[
            LangGraphAGUIAgent(
                name="recommendation_agent",
                description="Health insurance recommendation assistant that collects user details and provides personalized recommendations.",
                graph=graph,
            ),
        ]
    )

    add_fastapi_endpoint(app, sdk, "/copilotkit")

    yield

    await app.state._checkpointer_cm.__aexit__(None, None, None)


app = FastAPI(lifespan=lifespan)


@app.get("/healthz")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("src.server:app", host="0.0.0.0", port=port, reload=True, reload_dirs=["src"])
