from src.agents.data_analysis.state import DataAnalysisState
from src.agents.data_analysis.prompts import GENERATE_ANSWER_PROMPT
from src.llm.model_provider import get_llm
from src.core.logger import get_logger

logger = get_logger(__name__)

def generate_answer(state: DataAnalysisState) -> DataAnalysisState:
    """ Synthesize the execution result in natural language answer."""
    
    logger.info("Generating the final answer.. ")
    
    if state.execution_error:
        state.final_answer = (
            f"I encountered an error while running the analysis. {state.execution_error}"
            "Please check your data file pr rephrase you question. "
        )
        
        return state
    
    result_str = str(state.execution_error)[:3000] 
    chart_note = (
        "A chart has been generated and saved"  if state.chart_path else ""
    )
    
    prompt = GENERATE_ANSWER_PROMPT.format(
        query = state.user_query,
        result= result_str,
        chart_note = chart_note
    )
    
    llm = get_llm()
    
    response = llm.invoke(prompt)
    
    state.final_answer = response.content if hasattr(response, "content") else str(response)
    
    logger.info("Answer generated")
    
    return state