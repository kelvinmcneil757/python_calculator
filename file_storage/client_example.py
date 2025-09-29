#!/usr/bin/env python3
"""
Example client for using the FastAPI LLM Analyzer
"""

import requests
import json
import pandas as pd
from typing import Dict, Any

class ETLAnalyzerClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
    
    def analyze_local_excel(self, analysis_type: str = "general") -> Dict[str, Any]:
        """Analyze the local Excel file"""
        response = requests.get(f"{self.base_url}/analyze/local/excel", 
                              params={"analysis_type": analysis_type})
        return response.json()
    
    def analyze_local_json(self, analysis_type: str = "general") -> Dict[str, Any]:
        """Analyze the local JSON file"""
        response = requests.get(f"{self.base_url}/analyze/local/json", 
                              params={"analysis_type": analysis_type})
        return response.json()
    
    def analyze_uploaded_file(self, file_path: str, analysis_type: str = "general") -> Dict[str, Any]:
        """Upload and analyze a file"""
        with open(file_path, 'rb') as f:
            files = {"file": f}
            data = {"analysis_type": analysis_type}
            response = requests.post(f"{self.base_url}/analyze/upload", 
                                   files=files, data=data)
        return response.json()
    
    def analyze_dataframe(self, df: pd.DataFrame, analysis_type: str = "general", 
                         custom_prompt: str = None) -> Dict[str, Any]:
        """Analyze a pandas DataFrame directly"""
        data_json = df.to_json(orient='records')
        payload = {
            "data": data_json,
            "analysis_type": analysis_type,
            "custom_prompt": custom_prompt
        }
        response = requests.post(f"{self.base_url}/analyze/data", json=payload)
        return response.json()

def main():
    # Initialize client
    client = ETLAnalyzerClient()
    
    print("🚀 ETL Data LLM Analyzer Client Examples")
    print("=" * 50)
    
    try:
        # Example 1: Analyze local Excel file
        print("\n📊 Analyzing local Excel file...")
        excel_result = client.analyze_local_excel("business_insights")
        print(f"✅ Analysis complete! Summary: {excel_result['data_summary']['total_records']} records")
        print(f"📝 Analysis preview: {excel_result['analysis'][:200]}...")
        
        # Example 2: Analyze local JSON file
        print("\n📋 Analyzing local JSON file...")
        json_result = client.analyze_local_json("statistical")
        print(f"✅ Analysis complete! Summary: {json_result['data_summary']['total_records']} records")
        print(f"📊 Statistical insights: {json_result['analysis'][:200]}...")
        
        # Example 3: Custom analysis with specific prompt
        print("\n🎯 Custom analysis with specific prompt...")
        df = pd.read_excel("file_storage/in/sample_etl_data.xlsx")
        custom_prompt = """
        Focus specifically on:
        1. Which country has the highest average purchase amount?
        2. What is the age distribution of high-value customers (>$400)?
        3. Are there any seasonal patterns in the purchase dates?
        4. Recommend targeted marketing strategies for each country.
        """
        
        custom_result = client.analyze_dataframe(df, "general", custom_prompt)
        print(f"✅ Custom analysis complete!")
        print(f"🎯 Custom insights: {custom_result['analysis'][:300]}...")
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the API server.")
        print("💡 Make sure to start the server first with: python fastapi_llm_analyzer.py")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()