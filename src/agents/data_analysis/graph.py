from langgraph.graph import StateGraph,END

from src.agents.data_analysis.state import DataAnalysisState
# correct
from src.agents.data_analysis.nodes.load_dataset import load_dataset
from src.agents.data_analysis.nodes.analysis_query import analyze_query
from src.agents.data_analysis.nodes.run_analysis import run_analysis
from src.agents.data_analysis.nodes.generate_answer import generate_answer


def should_retry(state:DataAnalysisState) -> str:
    """ Route to END or back to analyze_query on execution error."""
    if state.execution_error and not getattr(state,"_retried",False):
        state._retried = True
        return "analyze_query"
    return "generate_answer"



def build_graph() ->StateGraph:
    graph = StateGraph(DataAnalysisState)
    
    
    graph.add_node("load_dataset",load_dataset)
    graph.add_node("analyze_query",analyze_query)
    graph.add_node("run_analysis",run_analysis)
    graph.add_node("generate_answer",generate_answer)
    
    
    graph.set_entry_point("load_dataset")
    graph.add_edge("load_dataset","analyze_query")
    graph.add_edge("analyze_query","run_analysis")
    graph.add_conditional_edges(
        "run_analysis" ,
        should_retry,
        {
            "analyze_query" : "analyze_query",
            "generate_answer" : "generate_answer",
        },   
    )
    
    graph.add_edge("generate_answer",END)
    
    return graph.compile()

""" Singleton compiled graph"""
agent_graph = build_graph()
    