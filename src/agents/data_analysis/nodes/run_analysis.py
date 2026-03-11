import os
from src.agents.data_analysis.state import DataAnalysisState
from src.tools.analysis.query_executor import execute_code
from src.core.logger import get_logger

from src.core.config import CHART_OUTPUT_PATH

logger = get_logger(__name__)

def run_analysis(state : DataAnalysisState) -> DataAnalysisState:
    """ Execute the generated pandas code against the loaded dataset. """
    
    logger.info("Running analysis code ..")
    
    result , error = execute_code(
        code = state.generated_code,
        df = state.dataset,
        chart_path = CHART_OUTPUT_PATH,
    )
    
    if error:
        logger.warning(f"Execution error {error}")
        state.execution_error  = error
        state.execution_result = None
    else:
        state.execution_result = result
        state.execution_error = error
        if os.path.exists(CHART_OUTPUT_PATH):
            state.chart_path = CHART_OUTPUT_PATH
            logger.info("Chart generated.")

    return state