import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg') # Set backend to Agg for non-interactive environments
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
import json
import plotly.express as px

def generate_static_charts(df: pd.DataFrame):
    """Generate static charts for free tier (returns base64 strings)."""
    charts = []
    
    num_df = df.select_dtypes(include=[np.number])
    cat_df = df.select_dtypes(include=['object', 'category'])
    
    # 1. Correlation Heatmap
    if not num_df.empty and len(num_df.columns) > 1:
        plt.figure(figsize=(8, 6))
        # Limit to top 10 numeric columns
        corr = num_df.iloc[:, :10].corr()
        sns.heatmap(corr, annot=False, cmap='coolwarm', fmt=".2f")
        plt.title('Correlation Heatmap (Numeric Variables)')
        plt.tight_layout()
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png', transparent=True)
        plt.close()
        buf.seek(0)
        img_b64 = base64.b64encode(buf.read()).decode('utf-8')
        charts.append({
            "title": "Correlation Heatmap",
            "type": "static",
            "data": f"data:image/png;base64,{img_b64}"
        })
        
    # 2. Histogram of the first numeric column
    if not num_df.empty:
        first_num_col = num_df.columns[0]
        plt.figure(figsize=(8, 6))
        sns.histplot(df[first_num_col].dropna(), kde=True, color='skyblue')
        plt.title(f'Distribution of {first_num_col}')
        plt.tight_layout()
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png', transparent=True)
        plt.close()
        buf.seek(0)
        img_b64 = base64.b64encode(buf.read()).decode('utf-8')
        charts.append({
            "title": f"Distribution of {first_num_col}",
            "type": "static",
            "data": f"data:image/png;base64,{img_b64}"
        })

    # 3. Bar chart of the first categorical column
    if not cat_df.empty:
        first_cat_col = cat_df.columns[0]
        plt.figure(figsize=(8, 6))
        df[first_cat_col].value_counts().head(10).plot(kind='bar', color='orchid')
        plt.title(f'Top Categories in {first_cat_col}')
        plt.tight_layout()
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png', transparent=True)
        plt.close()
        buf.seek(0)
        img_b64 = base64.b64encode(buf.read()).decode('utf-8')
        charts.append({
            "title": f"Top Categories in {first_cat_col}",
            "type": "static",
            "data": f"data:image/png;base64,{img_b64}"
        })
        
    return charts[:3] # Ensure max 3 static charts for free tier

def generate_interactive_charts(df: pd.DataFrame):
    """Generate interactive charts for pro tier (returns Plotly JSON strings)."""
    charts = []
    
    num_df = df.select_dtypes(include=[np.number])
    cat_df = df.select_dtypes(include=['object', 'category'])
    
    # 1. Interactive Histogram
    if not num_df.empty:
        first_num_col = num_df.columns[0]
        fig = px.histogram(df, x=first_num_col, title=f"Distribution of {first_num_col}", template="plotly_dark")
        charts.append({
            "title": f"Distribution of {first_num_col}",
            "type": "interactive",
            "data": json.loads(fig.to_json())
        })
        
    # 2. Interactive Scatter Plot
    if len(num_df.columns) >= 2:
        col1, col2 = num_df.columns[0], num_df.columns[1]
        fig2 = px.scatter(df, x=col1, y=col2, title=f"Scatter: {col1} vs {col2}", template="plotly_dark")
        charts.append({
            "title": f"{col1} vs {col2}",
            "type": "interactive",
            "data": json.loads(fig2.to_json())
        })
        
    # 3. Interactive Bar Chart
    if not cat_df.empty:
        first_cat_col = cat_df.columns[0]
        counts = df[first_cat_col].value_counts().reset_index().head(15)
        counts.columns = [first_cat_col, 'count']
        fig3 = px.bar(counts, x=first_cat_col, y='count', title=f"Top Categories in {first_cat_col}", template="plotly_dark")
        charts.append({
            "title": f"Top Categories in {first_cat_col}",
            "type": "interactive",
            "data": json.loads(fig3.to_json())
        })
        
    return charts
