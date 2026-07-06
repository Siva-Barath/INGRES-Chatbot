"""
INGRES Groundwater AI - FastAPI Backend
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import os
import logging
import pandas as pd
from chatbot import process_query

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(os.path.join(os.path.dirname(__file__), 'app.log'), encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="INGRES Groundwater AI",
    description="AI-powered groundwater decision support system for Tamil Nadu",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatQuery(BaseModel):
    query: str


@app.post("/chat")
async def chat(q: ChatQuery):
    """Main chatbot endpoint — intent parsed by AI, data from verified CSV dataset."""
    try:
        if not q.query or not q.query.strip():
            return {"answer": "Please enter a query.", "type": "error"}

        logger.info(f"Chat query: {q.query}")
        result = process_query(q.query.strip())
        logger.info(f"Response type: {result.get('type')} | NLP: {result.get('debug', {}).get('nlp_source', 'unknown')}")

        return json.loads(json.dumps(result, default=str))

    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        return {"answer": "Something went wrong. Please try again.", "type": "error"}


@app.get("/api/data/summary")
async def get_data_summary():
    """Dataset summary — districts, years, total records."""
    try:
        csv_path = os.path.join(os.path.dirname(__file__), 'groundwater_data.csv')
        if not os.path.exists(csv_path):
            raise HTTPException(status_code=404, detail="Dataset not found")
        df = pd.read_csv(csv_path)
        return {
            "total_records": len(df),
            "districts": int(df['district'].nunique()),
            "taluks": int(df['taluk'].nunique()),
            "years": sorted(df['year'].unique().tolist()),
            "categories": df['stage_category'].unique().tolist(),
            "district_list": sorted(df['district'].unique().tolist())
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/data/search")
async def search_data(district: str = None, taluk: str = None, year: str = None):
    """Search groundwater data by district, taluk, or year."""
    try:
        csv_path = os.path.join(os.path.dirname(__file__), 'groundwater_data.csv')
        df = pd.read_csv(csv_path)
        if district:
            df = df[df['district'].str.upper() == district.upper()]
        if taluk:
            df = df[df['taluk'].str.upper() == taluk.upper()]
        if year:
            df = df[df['year'] == year]
        return {"count": len(df), "data": df.to_dict('records')[:50]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/locations")
async def get_locations():
    """List all available districts and taluks."""
    try:
        csv_path = os.path.join(os.path.dirname(__file__), 'groundwater_data.csv')
        df = pd.read_csv(csv_path)
        return {
            "districts": sorted(df['district'].unique().tolist()),
            "taluks": sorted(df['taluk'].unique().tolist())
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "version": "2.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
