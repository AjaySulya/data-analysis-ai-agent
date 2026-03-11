import pandas as pd
import pytest
from unittest.mock import patch, MagicMock
from src.agents.data_analysis.state import DataAnalysisState


# ── Fixtures ──────────────────────────────────────────────────

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "product": ["A", "B", "C"],
        "sales":   [100, 200, 300],
        "region":  ["North", "South", "North"],
    })


@pytest.fixture
def base_state(sample_df):
    state = DataAnalysisState()
    state.user_query = "What is the total sales?"
    state.dataset = sample_df
    state.schema = {"product": {"dtype": "object"}, "sales": {"dtype": "int64"}}
    state.dataset_summary = "3 rows × 3 columns."
    return state


# ── load_dataset node ─────────────────────────────────────────

def test_load_dataset_populates_state(tmp_path):
    from src.agents.data_analysis.nodes.load_dataset import load_dataset

    # create a temp CSV
    csv_file = tmp_path / "test.csv"
    csv_file.write_text("product,sales\nA,100\nB,200")

    state = DataAnalysisState()
    state.file_path = str(csv_file)
    state.user_query = "What is total sales?"

    result = load_dataset(state)

    assert result.dataset is not None
    assert result.schema is not None
    assert result.dataset_summary != ""
    assert result.dataset.shape == (2, 2)


def test_load_dataset_missing_file():
    from src.agents.data_analysis.nodes.load_dataset import load_dataset

    state = DataAnalysisState()
    state.file_path = "nonexistent.csv"
    state.user_query = "test"

    with pytest.raises(FileNotFoundError):
        load_dataset(state)


# ── analyze_query node ────────────────────────────────────────

def test_analyze_query_populates_state(base_state):
    from src.agents.data_analysis.nodes.analysis_query import analyze_query

    mock_response = MagicMock()
    mock_response.content = '''{
        "query_intent": "aggregation",
        "analysis_plan": ["Group by product", "Sum sales"],
        "generated_code": "result = df['sales'].sum()"
    }'''

    with patch("src.agents.data_analysis_agent.nodes.analyze_query.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_response
        result = analyze_query(base_state)

    assert result.query_intent == "aggregation"
    assert len(result.analysis_plan) == 2
    assert result.generated_code == "result = df['sales'].sum()"


def test_analyze_query_intent_values(base_state):
    from src.agents.data_analysis.nodes.analysis_query import analyze_query

    mock_response = MagicMock()
    mock_response.content = '''{
        "query_intent": "filter",
        "analysis_plan": ["Filter rows"],
        "generated_code": "result = df[df['sales'] > 100]"
    }'''

    with patch("src.agents.data_analysis_agent.nodes.analyze_query.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_response
        result = analyze_query(base_state)

    assert result.query_intent in [
        "aggregation", "filter", "trend",
        "comparison", "distribution", "correlation", "other", "filter"
    ]


def test_analyze_query_llm_called_once(base_state):
    from src.agents.data_analysis.nodes.analysis_query import analyze_query

    mock_response = MagicMock()
    mock_response.content = '''{
        "query_intent": "aggregation",
        "analysis_plan": ["Sum sales"],
        "generated_code": "result = df['sales'].sum()"
    }'''

    with patch("src.agents.data_analysis_agent.nodes.analyze_query.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_response
        analyze_query(base_state)
        mock_llm.return_value.invoke.assert_called_once()


# ── run_analysis node ─────────────────────────────────────────

def test_run_analysis_success(base_state):
    from src.agents.data_analysis.nodes.run_analysis import run_analysis

    base_state.generated_code = "result = df['sales'].sum()"
    result = run_analysis(base_state)

    assert result.execution_error is None
    assert result.execution_result == 600


def test_run_analysis_sets_error_on_bad_code(base_state):
    from src.agents.data_analysis.nodes.run_analysis import run_analysis

    base_state.generated_code = "result = df['nonexistent'].sum()"
    result = run_analysis(base_state)

    assert result.execution_result is None
    assert result.execution_error is not None
    assert "KeyError" in result.execution_error


def test_run_analysis_chart_path_set(base_state, tmp_path):
    from src.agents.data_analysis.nodes.run_analysis import run_analysis

    base_state.generated_code = """
import matplotlib.pyplot as plt
df['sales'].plot(kind='bar')
result = 'done'
"""
    with patch("src.agents.data_analysis_agent.nodes.run_analysis.CHART_OUTPUT_PATH",
               str(tmp_path / "chart.png")):
        result = run_analysis(base_state)

    assert result.execution_result == "done"


# ── generate_answer node ──────────────────────────────────────

def test_generate_answer_success(base_state):
    from src.agents.data_analysis.nodes.generate_answer import generate_answer

    base_state.execution_result = 600
    base_state.execution_error = None

    mock_response = MagicMock()
    mock_response.content = "The total sales is 600."

    with patch("src.agents.data_analysis_agent.nodes.generate_answer.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_response
        result = generate_answer(base_state)

    assert result.final_answer == "The total sales is 600."


def test_generate_answer_on_execution_error(base_state):
    from src.agents.data_analysis.nodes.generate_answer import generate_answer

    base_state.execution_error = "KeyError: 'nonexistent'"
    base_state.execution_result = None

    result = generate_answer(base_state)

    # should return error message without calling LLM
    assert "error" in result.final_answer.lower()


def test_generate_answer_llm_not_called_on_error(base_state):
    from src.agents.data_analysis.nodes.generate_answer import generate_answer

    base_state.execution_error = "some error"

    with patch("src.agents.data_analysis.nodes.generate_answer.get_llm") as mock_llm:
        generate_answer(base_state)
        mock_llm.assert_not_called()   # LLM should be skipped on error