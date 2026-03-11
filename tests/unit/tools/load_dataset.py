import pytest
from src.tools.data.loader import load_file
from src.core.logger import get_logger

logger = get_logger(__name__)

def test_load_csv(tmp_path):
    file = tmp_path / "test.csv"
    file.write_text("name,age\nAlice,30\nBob,25")
    df = load_file(str(file))
    assert df.shape == (2, 2)
    assert list(df.columns) == ["name", "age"]
    logger.info("test data created.")

def test_unsupported_extension(tmp_path):
    file = tmp_path / "test.txt"
    file.write_text("hello")
    with pytest.raises(ValueError):
        load_file(str(file))

def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_file("nonexistent.csv")