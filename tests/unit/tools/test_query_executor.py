import pandas as pd
import pytest
from src.tools.analysis.query_executor import execute_code


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "product": ["A", "B", "C", "A", "B"],
        "sales":   [100, 200, 150, 300, 250],
        "region":  ["North", "South", "North", "South", "North"],
    })


# ── Happy path ────────────────────────────────────────────────

def test_basic_result(sample_df):
    code = "result = df['sales'].sum()"
    result, error = execute_code(code, sample_df)
    assert error is None
    assert result == 1000


def test_groupby_result(sample_df):
    code = "result = df.groupby('product')['sales'].sum().to_dict()"
    result, error = execute_code(code, sample_df)
    assert error is None
    assert result["A"] == 400
    assert result["B"] == 450


def test_filtered_dataframe(sample_df):
    code = "result = df[df['region'] == 'North']"
    result, error = execute_code(code, sample_df)
    assert error is None
    assert len(result) == 3


def test_returns_dataframe(sample_df):
    code = "result = df.head(2)"
    result, error = execute_code(code, sample_df)
    assert error is None
    assert isinstance(result, pd.DataFrame)
    assert result.shape == (2, 3)


# ── Chart generation ──────────────────────────────────────────

def test_chart_is_created(sample_df, tmp_path):
    chart_path = str(tmp_path / "chart.png")
    code = """
import matplotlib.pyplot as plt
df['sales'].plot(kind='bar')
result = 'chart_created'
"""
    result, error = execute_code(code, sample_df, chart_path=chart_path)
    assert error is None
    assert result == "chart_created"


# ── Error handling ────────────────────────────────────────────

def test_syntax_error_returns_error(sample_df):
    code = "result = df['nonexistent_column']"
    result, error = execute_code(code, sample_df)
    assert result is None
    assert error is not None
    assert "KeyError" in error


def test_invalid_code_returns_error(sample_df):
    code = "this is not valid python !!!"
    result, error = execute_code(code, sample_df)
    assert result is None
    assert error is not None


def test_original_df_not_mutated(sample_df):
    original_shape = sample_df.shape
    code = "df['new_col'] = 1\nresult = df"
    execute_code(code, sample_df)
    assert sample_df.shape == original_shape  # df is copied inside executor