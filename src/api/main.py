import os 
import shutil
import uuid 
from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.responses import FileResponse, JSONResponse

from src.agents.data_analysis.graph import agent_graph
from src.agents.data_analysis.state import DataAnalysisState
from src.core.config import SUPPORTED_FILE_EXTENSIONS, MAX_DISPLAY_ROW
from src.core.logger import get_logger
from src.core.settings import settings

logger = get_logger(__name__)

app = FastAPI(
    title="Data Analysis Agent",
    description="Upload the dataset and ask questions about it in plain English.",
    version="0.1.0",
)

UPLOAD_DIR = Path(settings.data_dir) / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "app": settings.app_name}


@app.post("/analyze")
async def analyze(
    query: str = Form(..., description="Natural Language questions about the dataset."),
    file: UploadFile = File(..., description="CSV, Excel, Parquet, or JSON file"),
) -> JSONResponse:
    """Upload a dataset and ask a question. Returns a natural language answer and optional chart URL."""

    # 1. Validate extension
    suffix = Path(file.filename).suffix.lower()
    if suffix not in SUPPORTED_FILE_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type {suffix}. Allowed {SUPPORTED_FILE_EXTENSIONS}."
        )

    # 2. Save upload  ← was wrongly indented inside the if block before
    file_id = uuid.uuid4().hex
    file_path = UPLOAD_DIR / f"{file_id}{suffix}"

    with file_path.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    logger.info(f"Received query='{query}' | file='{file.filename}' | saved={file_path}")

    # 3. Run agent
    try:
        initial_state = DataAnalysisState(
            user_query=query,
            file_path=str(file_path),
        )
        final_state = agent_graph.invoke(initial_state)

        response_data: dict = {
            "query": query,
            "answer": str(final_state.final_answer),
            "intent": str(final_state.query_intent),
            "chart": f"/chart/{file_id}" if final_state.chart_path else None,
        }

        if final_state.execution_result is not None:
            response_data["result_preview"] = str(final_state.execution_result)

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    finally:
        file_path.unlink(missing_ok=True)  # always clean up

    # 4. Return  ← outside try/finally
    return JSONResponse(content=response_data)


@app.get("/chart/{file_id}")
def get_chart(file_id: str) -> FileResponse:
    chart_path = Path("chart.png")
    if not chart_path.exists():
        raise HTTPException(status_code=404, detail="Chart not found")
    return FileResponse(chart_path, media_type="image/png")