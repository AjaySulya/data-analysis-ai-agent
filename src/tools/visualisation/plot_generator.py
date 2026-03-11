import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from src.tools.visualisation.charts import ChartConfig,validate_config


def generate_plot(df : pd.DataFrame,config : ChartConfig) -> str:
    """
    Generate and save the chart based on ChartConfig.
    Returns the output file path.
    """
    validate_config(config=config)
    
    fig, ax = plt.subplots(figsize = config.figsize)
    
    
    match config.chart_type:
        case "bar":
            df.plot(kind="bar", x=config.x_col, y=config.y_col, ax=ax, color=config.color, legend=False)
        case "line":
            df.plot(kind="line", x=config.x_col, y=config.y_col, ax=ax, color=config.color)
        case "scatter":
            df.plot(kind="scatter", x=config.x_col, y=config.y_col, ax=ax, color=config.color)
        case "pie":
            df[config.y_col].plot(kind="pie", ax=ax, labels=df[config.x_col], autopct="%1.1f%%")
        case "hist":
            df[config.x_col].plot(kind="hist", ax=ax, color=config.color, edgecolor="white")
        case "box":
            df[[config.y_col]].plot(kind="box", ax=ax)
        case "heatmap":
            numeric_df = df.select_dtypes(include="number")
            sns.heatmap(numeric_df.corr(), annot=True, fmt=".2f", ax=ax, cmap="coolwarm")
            
    ax.set_title(config.title)
    if config.xlabel:
        ax.set_xlabel(config.xlabel)
    if config.ylabel:
        ax.set_ylabel(config.ylabel)
    
    plt.tight_layout()
    plt.savefig(config.output_path, dpi=150, bbox_inches="tight")
    plt.close()
    
    
    return config.output_path