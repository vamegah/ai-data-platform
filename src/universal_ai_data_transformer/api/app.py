from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel


class LivenessResponse(BaseModel):
    status: Literal["ok"]


app = FastAPI(
    title="Universal AI Data Transformation API",
    version="0.1.0",
)


@app.get("/health/live", response_model=LivenessResponse, tags=["operations"])
def liveness() -> LivenessResponse:
    """Report that the API process is responsive without exposing dependency state."""
    return LivenessResponse(status="ok")
