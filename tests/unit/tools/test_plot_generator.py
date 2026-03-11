import pandas as pd
import pytest
from src.tools.visualisation.charts import ChartConfig
from src.tools.visualisation.plot_generator import generate_plot


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "category": ["A", "B", "C", "D"],
        "value":    [10, 25, 15, 30],
    })


@pytest.fixture
def numeric_df():
    return pd.DataFrame({
        "age":    [25, 30, 35, 40],
        "salary": [50000, 60000, 70000, 80000],
        "score":  [88, 92, 78, 95],
    })


# ── Chart file creation ───────────────────────────────────────

def test_bar_chart_created(sample_df, tmp_path):
    config = ChartConfig(
        chart_type="bar",
        x_col="category",
        y_col="value",
        title="Test Bar",
        output_path=str(tmp_path / "bar.png"),
    )
    path = generate_plot(sample_df, config)
    assert path == str(tmp_path / "bar.png")
    assert (tmp_path / "bar.png").exists()


def test_line_chart_created(sample_df, tmp_path):
    config = ChartConfig(
        chart_type="line",
        x_col="category",
        y_col="value",
        output_path=str(tmp_path / "line.png"),
    )
    generate_plot(sample_df, config)
    assert (tmp_path / "line.png").exists()


def test_hist_chart_created(numeric_df, tmp_path):
    config = ChartConfig(
        chart_type="hist",
        x_col="age",
        output_path=str(tmp_path / "hist.png"),
    )
    generate_plot(numeric_df, config)
    assert (tmp_path / "hist.png").exists()


def test_heatmap_created(numeric_df, tmp_path):
    config = ChartConfig(
        chart_type="heatmap",
        output_path=str(tmp_path / "heatmap.png"),
    )
    generate_plot(numeric_df, config)
    assert (tmp_path / "heatmap.png").exists()


def test_scatter_chart_created(numeric_df, tmp_path):
    config = ChartConfig(
        chart_type="scatter",
        x_col="age",
        y_col="salary",
        output_path=str(tmp_path / "scatter.png"),
    )
    generate_plot(numeric_df, config)
    assert (tmp_path / "scatter.png").exists()


# ── Validation ────────────────────────────────────────────────

def test_invalid_chart_type_raises(sample_df, tmp_path):
    config = ChartConfig(
        chart_type="invalid_type",
        x_col="category",
        y_col="value",
        output_path=str(tmp_path / "bad.png"),
    )
    with pytest.raises(ValueError):
        generate_plot(sample_df, config)


def test_returns_output_path(sample_df, tmp_path):
    config = ChartConfig(
        chart_type="bar",
        x_col="category",
        y_col="value",
        output_path=str(tmp_path / "out.png"),
    )
    result = generate_plot(sample_df, config)
    assert isinstance(result, str)
    assert result.endswith(".png")