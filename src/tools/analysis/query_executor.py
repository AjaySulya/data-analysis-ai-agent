import traceback
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from typing import Any , Tuple


def execute_code(
    code : str,
    df : pd.DataFrame,
    chart_path : str = "chart.png",
       
 ) -> Tuple[Any , str | None]:
    """  
    Execute LLM generated pandas or matplotlib code in sandboxed namespace. 
    
    return:
            (result , error message ) -- error message None of success.
    """
    
    local_ns:dict[str , Any] = {
        "df" : df.copy(),
        "pd" : pd,
        "plt" : plt,
        "chart_path" : chart_path,
        "result" : None,
    }
    
    try:
        exec(compile(code,"<llm_generated>","exec"),{},local_ns)
        if plt.get_fignums():
            plt.savefig(chart_path,bbox_inches = "tight",dpi = 150)
            plt.close("all")
            
        return local_ns.get("result") , None
    except Exception:
        plt.close('all')
        return None , traceback.format_exc()
    