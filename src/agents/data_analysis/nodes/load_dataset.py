from src.agents.data_analysis.state import DataAnalysisState
from src.tools.data.loader import load_file
from src.tools.data.schema_detector import detect_schema
from src.core.logger import get_logger

logger = get_logger(__name__)

def load_dataset(state: DataAnalysisState) -> DataAnalysisState:
    """ Load the dataset from file_path and detect its schema. """
    logger.info(f"Load dataset from : {state.file_path}")
    
    df = load_file(state.file_path)
    schema = detect_schema(df)
    
    state.dataset = df
    state.schema = schema
    state.dataset_summary = (
        f"{len(df)} rows × {len(df.columns)} columns. "
        f"Columns: {', '.join(df.columns.tolist())}."
    )
    
    logger.info(f"DataSet loaded {state.dataset_summary}")
    
    return state

