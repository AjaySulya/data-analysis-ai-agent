import pandas as pd
from typing import Any


class PandasEngine:
    """" This wrapper around pandas  for safe DataFrame operations."""
    
    def __init__(self,df : pd.DataFrame):
        self.df = df.copy()
        
    def head(self,n :int = 5) -> pd.DataFrame:
        return self.pd.head(n)
    
    def describe(self) -> pd.DataFrame:
        return self.pd.describe(include = "all")
    
    def filter_rows(self,query:str) -> pd.DataFrame:
        """ Filter using pandas query string """
        return self.df.query(query)
    
    def groupby_agg(
        self,
        group_col : str | list[str],
        agg_col : str,
        agg_func : str = "sum",
    ) -> pd.DataFrame:
        
        return self.df.groupby(group_col)[agg_col].agg(agg_func).reset_index()
    
    def sort(self,by :str = str | list(str) , ascending : bool = True) -> pd.DataFrame:
        return self.df.sort_values(by=by,ascending=ascending)
    
    def value_count(self,col:str) -> pd.Series:
        return self.df[col].value_counts()
    
    def correlation(self) -> pd.DataFrame:
        return self.df.select_dtypes(include="number").corr()
    
    
    def run_query(self,code:str) -> Any:
        """ Execute the arbitrary pandas code with 'df' in scope. Return 'result'. """
        
        local_ns : dict[str, Any] = {"df" : self.df , "pd":pd}
        
        exec(compile(code,"<string>","exec"), {} , local_ns)  
        return local_ns.get("result")