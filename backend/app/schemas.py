from pydantic import BaseModel, Field


class EvalRequest(BaseModel):
    expression: str = Field(..., max_length=500)


class EvalResponse(BaseModel):
    input: str
    result: str
    latex: str
    numeric: str | None = None