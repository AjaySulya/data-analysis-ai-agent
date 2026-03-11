import pandas as pd


def detect_schema(df: pd.DataFrame) -> dict:
    """
    Detect the schema and basic statistics for the each columns.
    Return a dict suitable for passing to LLM prompts.
    """
    
    schema = {}
    
    for col in df.columns:
        series = df[col]
        dtype = str(series.dtype)
        null_count = int(series.isna().sum())
        null_pct = round(null_count / len(df) * 100 ,1) if len(df) else 0
        
        col_info = {
            "dtype" : dtype,
            "null_count" : null_count,
            "null_pct" : null_pct,
        }
        
        if pd.api.types.is_numeric_dtype(series):
            col_info.update({
                "min": round(float(series.min()), 4) if not series.isna().all() else None,
                "max" : round(float(series.max()), 4) if not series.isna().all() else None,
                "mean" : round(float(series.mean()), 4) if not series.isna().all() else None,
            })
            
        elif pd.api.types.is_datetime64_any_dtype(series):
            col_info.update({
                "min" : str(series.min()),
                "max" : str(series.max()),
            })
            
        else:
            unique = series.nunique()
            col_info["unique_values"] = unique
            
            if unique <= 20:
                col_info["sample_values"] = series.dropna().unique().tolist()[:10]
                
                
        schema[col] = col_info
    
    return schema