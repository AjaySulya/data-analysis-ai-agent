from dataclasses import dataclass
from typing import Optional
from src.core.config import CHART_TYPES,DEFAULT_CHART_FILENAME
@dataclass
class ChartConfig:
    chart_type : str
    x_col: Optional[str] = None
    y_col: Optional[str] = None
    title:str = ""
    xlabel: str = ""
    ylabel: str = ""
    color :str = "steelblue"
    figsize: tuple[int,int] = (10,6)
    output_path : str = DEFAULT_CHART_FILENAME
    
    
def validate_config(config:ChartConfig) -> None:
    if config.chart_type not in CHART_TYPES:
        raise ValueError(
            f"Unsupported chart type {config.chart_type} ."
            f"Choose from : {CHART_TYPES} ."
        )