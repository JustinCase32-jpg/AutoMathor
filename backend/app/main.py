from fastapi import FastAPI, HTTPException

from app.engine.evaluator import EvaluationError, EvaluationTimeout, evaluate
from app.parsing import ParseError
from app.schemas import EvalRequest, EvalResponse

app = FastAPI(title="AutoMathor API")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/evaluate", response_model=EvalResponse)
def evaluate_endpoint(req: EvalRequest) -> EvalResponse:
    try:
        data = evaluate(req.expression)
    except ParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except EvaluationTimeout as exc:
        raise HTTPException(status_code=408, detail=str(exc)) from exc
    except EvaluationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return EvalResponse(input=req.expression, **data)