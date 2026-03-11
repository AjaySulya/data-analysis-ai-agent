import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from src.api.main import app

client = TestClient(app)


# ── Fixtures ──────────────────────────────────────────────────

@pytest.fixture
def sample_csv(tmp_path):
    file = tmp_path / "sales.csv"
    file.write_text("product,sales,region\nA,100,North\nB,200,South\nC,300,North")
    return file


@pytest.fixture
def mock_agent_response():
    """Mock final state returned by the agent graph."""
    state = MagicMock()
    state.final_answer = "The total sales is 600."
    state.query_intent = "aggregation"
    state.execution_result = 600
    state.execution_error = None
    state.chart_path = None
    return state


# ── Health check ──────────────────────────────────────────────

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


# ── /analyze happy path ───────────────────────────────────────

def test_analyze_returns_200(sample_csv, mock_agent_response):
    with patch("src.api.main.agent_graph.invoke", return_value=mock_agent_response):
        with open(sample_csv, "rb") as f:
            response = client.post(
                "/analyze",
                data={"query": "What is the total sales?"},
                files={"file": ("sales.csv", f, "text/csv")},
            )

    assert response.status_code == 200


def test_analyze_returns_answer(sample_csv, mock_agent_response):
    with patch("src.api.main.agent_graph.invoke", return_value=mock_agent_response):
        with open(sample_csv, "rb") as f:
            response = client.post(
                "/analyze",
                data={"query": "What is the total sales?"},
                files={"file": ("sales.csv", f, "text/csv")},
            )

    print("STATUS:", response.status_code)
    print("BODY:", response.text)        # ← shows raw response
    data = response.json()
    assert data["answer"] == "The total sales is 600."

def test_analyze_no_chart_when_none(sample_csv, mock_agent_response):
    mock_agent_response.chart_path = None

    with patch("src.api.main.agent_graph.invoke", return_value=mock_agent_response):
        with open(sample_csv, "rb") as f:
            response = client.post(
                "/analyze",
                data={"query": "What is total sales?"},
                files={"file": ("sales.csv", f, "text/csv")},
            )

    assert response.json()["chart"] is None


def test_analyze_chart_url_when_generated(sample_csv, mock_agent_response):
    mock_agent_response.chart_path = "chart.png"

    with patch("src.api.main.agent_graph.invoke", return_value=mock_agent_response):
        with open(sample_csv, "rb") as f:
            response = client.post(
                "/analyze",
                data={"query": "Show me a chart"},
                files={"file": ("sales.csv", f, "text/csv")},
            )

    assert response.json()["chart"] is not None
    assert "/chart/" in response.json()["chart"]


def test_analyze_includes_result_preview(sample_csv, mock_agent_response):
    mock_agent_response.execution_result = 600

    with patch("src.api.main.agent_graph.invoke", return_value=mock_agent_response):
        with open(sample_csv, "rb") as f:
            response = client.post(
                "/analyze",
                data={"query": "What is total sales?"},
                files={"file": ("sales.csv", f, "text/csv")},
            )

    assert "result_preview" in response.json()


# ── /analyze error cases ──────────────────────────────────────

def test_analyze_unsupported_file_type(tmp_path):
    bad_file = tmp_path / "data.txt"
    bad_file.write_text("hello world")

    with open(bad_file, "rb") as f:
        response = client.post(
            "/analyze",
            data={"query": "What is this?"},
            files={"file": ("data.txt", f, "text/plain")},
        )

    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]


def test_analyze_missing_query(sample_csv):
    with open(sample_csv, "rb") as f:
        response = client.post(
            "/analyze",
            files={"file": ("sales.csv", f, "text/csv")},
        )

    assert response.status_code == 422   # FastAPI validation error


def test_analyze_missing_file():
    response = client.post(
        "/analyze",
        data={"query": "What is total sales?"},
    )

    assert response.status_code == 422


def test_analyze_agent_exception_returns_500(sample_csv):
    with patch("src.api.main.agent_graph.invoke", side_effect=Exception("Agent crashed")):
        with open(sample_csv, "rb") as f:
            response = client.post(
                "/analyze",
                data={"query": "What is total sales?"},
                files={"file": ("sales.csv", f, "text/csv")},
            )

    assert response.status_code == 500
    assert "Agent crashed" in response.json()["detail"]


# ── Excel file support ────────────────────────────────────────

def test_analyze_accepts_excel_file(tmp_path, mock_agent_response):
    import pandas as pd
    excel_file = tmp_path / "data.xlsx"
    pd.DataFrame({"a": [1, 2], "b": [3, 4]}).to_excel(excel_file, index=False)

    with patch("src.api.main.agent_graph.invoke", return_value=mock_agent_response):
        with open(excel_file, "rb") as f:
            response = client.post(
                "/analyze",
                data={"query": "Summarize this"},
                files={"file": ("data.xlsx", f,
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
            )

    assert response.status_code == 200