from typing import Any,Optional
from dataclasses import dataclass,field


@dataclass
class DataAnalysisState:
    """ State for the data analysis agent graph. """
    
    # Input
    user_query : str = ""
    file_path :     Optional[str] = None

    # DataSet info
    dataset : Optional[Any] = None
    schema : Optional[dict] = None
    dataset_summary : str = ""

    # Query analysis
    query_intent: str = ""                # e.g. "aggregation", "filter", "trend"
    analysis_plan: list[str] = field(default_factory=list)
    generated_code: str = ""

    # Execution
    execution_result: Optional[Any] = None
    execution_error: Optional[str] = None
    chart_path: Optional[str] = None

    # Output
    final_answer: str = ""
    messages: list[dict] = field(default_factory=list)
    
         