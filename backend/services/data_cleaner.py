import pandas as pd
import numpy as np

def basic_clean(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning available in Free Tier."""
    cleaned = df.copy()
    
    # 1. Strip whitespace from string columns
    str_cols = cleaned.select_dtypes(include=['object']).columns
    for col in str_cols:
        cleaned[col] = cleaned[col].apply(lambda x: str(x).strip() if pd.notnull(x) else x)
    
    # 2. Fill numeric nulls with median, categorical with mode
    for col in cleaned.columns:
        if cleaned[col].isnull().any():
            if np.issubdtype(cleaned[col].dtype, np.number):
                cleaned[col].fillna(cleaned[col].median(), inplace=True)
            else:
                mode_val = cleaned[col].mode()
                if not mode_val.empty:
                    cleaned[col].fillna(mode_val[0], inplace=True)
                else:
                    cleaned[col].fillna("Unknown", inplace=True)
                    
    # 3. Drop duplicate rows
    cleaned.drop_duplicates(inplace=True)
    
    return cleaned

def advanced_clean(df: pd.DataFrame) -> pd.DataFrame:
    """Advanced cleaning available in Pro Tier."""
    cleaned = df.copy()
    
    # 1. Outlier detection and capping using IQR for numeric columns
    num_cols = cleaned.select_dtypes(include=[np.number]).columns
    for col in num_cols:
        Q1 = cleaned[col].quantile(0.25)
        Q3 = cleaned[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        # Cap outliers
        cleaned[col] = np.where(cleaned[col] < lower_bound, lower_bound, cleaned[col])
        cleaned[col] = np.where(cleaned[col] > upper_bound, upper_bound, cleaned[col])
        
    # 2. Basic Categorical Encoding (Label Encoding for binary)
    cat_cols = cleaned.select_dtypes(include=['object', 'category']).columns
    for col in cat_cols:
        unique_vals = cleaned[col].nunique()
        if unique_vals == 2:
            # Simple label encoding for binary categories
            cleaned[col] = cleaned[col].astype('category').cat.codes
            
    return cleaned
