#!/usr/bin/env python3
"""
FastAPI application for ETL data analysis using OpenAI LLM
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import pandas as pd
import json
import io
from typing import Optional, Dict, Any
import os
from datetime import datetime
from openai import OpenAI
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="ETL Data LLM Analyzer",
    description="API for analyzing ETL data using OpenAI LLM",
    version="1.0.0"
)

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class DataAnalysisRequest(BaseModel):
    data: str  # JSON string of the data
    analysis_type: str = "general"  # general, statistical, business_insights, etc.
    custom_prompt: Optional[str] = None

class DataAnalysisResponse(BaseModel):
    analysis: str
    data_summary: Dict[str, Any]
    recommendations: Optional[str] = None

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "ETL Data LLM Analyzer API is running"}

@app.post("/analyze/upload", response_model=DataAnalysisResponse)
async def analyze_uploaded_file(
    file: UploadFile = File(...),
    analysis_type: str = "general"
):
    """
    Upload a file (Excel or JSON) and get LLM analysis
    """
    try:
        # Read file content
        content = await file.read()
        
        # Determine file type and read data
        if file.filename.endswith('.xlsx'):
            df = pd.read_excel(io.BytesIO(content))
        elif file.filename.endswith('.json'):
            # Try regular JSON first, then JSONL
            try:
                df = pd.read_json(io.BytesIO(content))
            except:
                df = pd.read_json(io.BytesIO(content), lines=True)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Please upload Excel (.xlsx) or JSON files.")
        
        # Convert dataframe to JSON for LLM analysis
        data_json = df.to_json(orient='records', indent=2)
        
        # Get analysis from LLM
        analysis = await get_llm_analysis(data_json, analysis_type)
        
        # Create data summary
        data_summary = create_data_summary(df)
        
        # Create response object
        response = DataAnalysisResponse(
            analysis=analysis,
            data_summary=data_summary,
            recommendations=None  # Could be extracted from LLM response
        )
        
        # Save to file
        filename = f"upload_{analysis_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        save_analysis_to_file(response.dict(), filename)
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/analyze/data", response_model=DataAnalysisResponse)
async def analyze_data_directly(request: DataAnalysisRequest):
    """
    Analyze data provided directly as JSON string
    """
    try:
        # Parse JSON data
        data = json.loads(request.data)
        df = pd.DataFrame(data)
        
        # Get analysis from LLM
        analysis = await get_llm_analysis(request.data, request.analysis_type, request.custom_prompt)
        
        # Create data summary
        data_summary = create_data_summary(df)
        
        # Create response object
        response = DataAnalysisResponse(
            analysis=analysis,
            data_summary=data_summary
        )
        
        # Save to file
        filename = f"direct_data_{request.analysis_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        save_analysis_to_file(response.dict(), filename)
        
        return response
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON data provided")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing data: {str(e)}")

@app.get("/analyze/local/{file_type}")
async def analyze_local_files(
    file_type: str,  # "excel" or "json"
    analysis_type: str = "general"
):
    """
    Analyze local files from the file_storage directory
    """
    try:
        if file_type == "excel":
            df = pd.read_excel("file_storage/in/sample_etl_data.xlsx")
        elif file_type == "json":
            df = pd.read_json("file_storage/in/sample_etl_data.json", lines=True)
        else:
            raise HTTPException(status_code=400, detail="file_type must be 'excel' or 'json'")
        
        # Convert to JSON for LLM
        data_json = df.to_json(orient='records', indent=2)
        
        # Get analysis
        analysis = await get_llm_analysis(data_json, analysis_type)
        
        # Create summary
        data_summary = create_data_summary(df)
        
        # Create response object
        response = DataAnalysisResponse(
            analysis=analysis,
            data_summary=data_summary
        )
        
        # Save to file
        filename = f"{file_type}_{analysis_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        save_analysis_to_file(response.dict(), filename)
        
        return response
        
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Local {file_type} file not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing local file: {str(e)}")

async def get_llm_analysis(data_json: str, analysis_type: str, custom_prompt: Optional[str] = None) -> str:
    """
    Send data to OpenAI LLM for analysis
    """
    # Define analysis prompts based on type
    prompts = {
        "general": """
        Analyze the following customer data and provide insights about:
        1. Customer demographics and behavior patterns
        2. Purchase trends and patterns
        3. Geographic distribution
        4. Any anomalies or interesting findings
        5. Business recommendations based on the data
        
        Data:
        """,
        "statistical": """
        Perform a statistical analysis of the following data and provide:
        1. Key statistical measures and distributions
        2. Correlation analysis between variables
        3. Outlier detection and analysis
        4. Statistical significance of patterns
        5. Predictive insights based on statistical trends
        
        Data:
        """,
        "business_insights": """
        Provide business intelligence insights from this customer data:
        1. Revenue optimization opportunities
        2. Customer segmentation analysis
        3. Market expansion recommendations
        4. Risk assessment and mitigation
        5. Strategic business recommendations
        
        Data:
        """
    }
    
    # Use custom prompt if provided, otherwise use predefined prompt
    if custom_prompt:
        prompt = custom_prompt + "\n\nData:\n"
    else:
        prompt = prompts.get(analysis_type, prompts["general"])
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Using more cost-effective model
            messages=[
                {
                    "role": "system",
                    "content": "You are a data analyst expert. Provide detailed, actionable insights from the data provided."
                },
                {
                    "role": "user",
                    "content": prompt + data_json
                }
            ],
            max_tokens=1500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting LLM analysis: {str(e)}")

def create_data_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Create a summary of the dataframe
    """
    summary = {
        "total_records": int(len(df)),
        "columns": list(df.columns),
        "data_types": {str(k): str(v) for k, v in df.dtypes.to_dict().items()},
        "missing_values": {str(k): int(v) for k, v in df.isnull().sum().to_dict().items()},
        "memory_usage": f"{df.memory_usage(deep=True).sum()} bytes"
    }
    
    # Add statistical summary for numeric columns
    numeric_cols = df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        describe_dict = df[numeric_cols].describe().to_dict()
        # Convert numpy types to native Python types
        summary["numeric_summary"] = {
            str(col): {str(stat): float(val) if pd.notnull(val) else None 
                      for stat, val in stats.items()}
            for col, stats in describe_dict.items()
        }
    
    return summary

def save_analysis_to_file(analysis_data: Dict[str, Any], filename: str) -> str:
    """
    Save analysis results to a JSON file in the file_storage/out directory
    """
    try:
        # Ensure output directory exists
        output_dir = "file_storage/out"
        os.makedirs(output_dir, exist_ok=True)
        
        # Create full file path
        file_path = os.path.join(output_dir, filename)
        
        # Add metadata to the analysis data
        output_data = {
            "timestamp": datetime.now().isoformat(),
            "filename": filename,
            "analysis_results": analysis_data
        }
        
        # Save to file
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Analysis saved to: {file_path}")
        return file_path
        
    except Exception as e:
        print(f"❌ Error saving analysis to file: {str(e)}")
        return ""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)