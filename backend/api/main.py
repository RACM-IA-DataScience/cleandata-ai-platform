from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io
from services import data_cleaner, visualizer

app = FastAPI(title="SaaS Data Cleaner API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FREE_TIER_MAX_ROWS = 10000
FREE_TIER_MAX_SIZE_MB = 5

@app.get("/")
def read_root():
    return {"status": "ok", "message": "API is running"}

@app.post("/api/upload")
async def upload_dataset(file: UploadFile = File(...), tier: str = "free"):
    # Read the file
    content = await file.read()
    
    # Check size limit
    size_mb = len(content) / (1024 * 1024)
    if tier == "free" and size_mb > FREE_TIER_MAX_SIZE_MB:
        raise HTTPException(status_code=400, detail=f"File size exceeds free tier limit of {FREE_TIER_MAX_SIZE_MB}MB.")
    
    # Try parsing CSV
    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail="Only valid CSV files are supported.")
    
    # Check rows limit
    if tier == "free" and len(df) > FREE_TIER_MAX_ROWS:
        raise HTTPException(status_code=400, detail=f"Number of rows exceeds free tier limit of {FREE_TIER_MAX_ROWS}.")
    
    # Clean Data
    cleaned_df = data_cleaner.basic_clean(df)
    
    if tier == "pro":
        cleaned_df = data_cleaner.advanced_clean(cleaned_df)
    
    # Generate Charts
    if tier == "free":
        charts = visualizer.generate_static_charts(cleaned_df)
    else:
        charts = visualizer.generate_interactive_charts(cleaned_df)
    
    # Generate Preview (always limited to 100 rows for preview)
    preview_data = cleaned_df.head(100).fillna("").to_dict(orient="records")
    
    # Generate Basic Stats
    stats = {
        "original_rows": len(df),
        "cleaned_rows": len(cleaned_df),
        "columns": list(cleaned_df.columns),
        "missing_values_handled": bool(df.isnull().values.any())
    }
    
    return {
        "status": "success",
        "stats": stats,
        "preview": preview_data,
        "charts": charts,
        "tier": tier
    }
