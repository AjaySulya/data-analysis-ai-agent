"""
Application level constants and feature flags.
Import from here rather than scattering magic values across modules.
"""

# Supported file extanssions for the dataset upload
SUPPORTED_FILE_EXTENSIONS = [".csv", ".xlsx", ".xls", ".parquet", ".json"]

# matplotlib supported chart types
CHART_TYPES = ["bar", "line", "scatter", "pie", "hist", "box", "heatmap"]

CHART_OUTPUT_PATH = "chart.png"

# max row display in API responses
MAX_DISPLAY_ROW = 100

# Execution timeout (seconds) 
EXECUTION_TIMEOUT_SECONDS = 30

# chart output filename
DEFAULT_CHART_FILENAME = "chart.png"

# LLM retry settings
MAX_LLM_RETRIES = 2
LLM_RETRY_DELAY_SECONDS = 2