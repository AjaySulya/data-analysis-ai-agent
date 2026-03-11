import json
from src.agents.data_analysis.state import DataAnalysisState
from src.agents.data_analysis.prompts import ANALYZE_QUERY_PROMPT
# correct
from src.llm.model_provider import get_llm

from src.core.logger import get_logger

logger = get_logger(__name__)

""" 
In this node analysis the user query by LLM and generate the analysis plan and code.
"""
def analyze_query(state: DataAnalysisState) -> DataAnalysisState:
    """Use LLM to interpret the query and generate an analysis plan + code ."""
    logger.info("Analyzing user query .")
    
    prompt  = ANALYZE_QUERY_PROMPT(
        schema = json.dumps(state.schema,indent=2),
        summary = state.dataset_summary,
        query = state.user_query,
    )
    
    llm = get_llm()
    
    response = llm.invoke(prompt)
    
    content = response.content if hasattr(response , "content") else str(response)
    
    # strip markdown fences if presents
    content = content.strip().removeprefix("'''json").removesuffix("'''").strip()
    
    parsed = json.loads(content)
    """ Updating the state"""
    state.query_intent = parsed.get("query intent" , "other")
    state.analysis_plan = parsed.get("analysis plan", [])
    state.generated_code = parsed.get("generated code", "")
    
    # logging info
    logger.info(f"Query intend {state.query_intent}")
    logger.info(f"Plan of state : {state.analysis_plan}")
    
    return state
    