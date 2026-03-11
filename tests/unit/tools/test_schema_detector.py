import pandas as pd
from src.tools.data.schema_detector import detect_schema

def test_numeric_columns():
    df = pd.DataFrame({"age": [25, 30, 35], "salary": [50000, 60000, 70000]})
    schema = detect_schema(df)
    assert "min" in schema["age"]
    assert "mean" in schema["salary"]

def test_categorical_columns():
    df = pd.DataFrame({"city": ["NYC", "LA", "NYC"]})
    schema = detect_schema(df)
    assert schema["city"]["unique_values"] == 2

def test_null_detection():
    df = pd.DataFrame({"score": [1.0, None, 3.0]})
    schema = detect_schema(df)
    assert schema["score"]["null_count"] == 1