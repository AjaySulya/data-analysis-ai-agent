from pathlib import Path
import pandas as pd
from src.core.config import SUPPORTED_FILE_EXTENSIONS

def load_file(file_path:str) -> pd.DataFrame:
    """
    Load the dataset from supported file format into a pandas dataframe.
    """
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found {file_path}")
    
    ext = path.suffix.lower()
    
    if ext not in SUPPORTED_FILE_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type {ext} . Supported {SUPPORTED_FILE_EXTENSIONS}"
        )
        
        loaders = {
                ".csv": pd.read_csv,
                ".xlsx": pd.read_excel,
                ".xls": pd.read_excel,
                ".parquet": pd.read_parquet,
                ".json": pd.read_json,
        }
        
        df = loaders[ext](file_path)
        df.columns = [str(c).strip() for c in df.columns] # normalize column names 
        
        return df 