# ETL Data LLM Analyzer

> **Personal Project Note**: This was a fun hands-on coding project where I typed out all the code myself! I used AI via github copilot as a helpful assistant to answer questions. 

### Sample Data
I've inc### Want to Add More Analysis Types?
1. Add new prompt templates in `get_llm_analysis()`
2. Update the `analysis_type` enum in the API
3. Test it with some data

### What File Types Work
- **Excel**: `.xlsx` files that pandas can read
- **JSON**: Regular JSON or JSONL (one JSON object per line)

## Contributing sample data to play with:
- **Excel**: Customer purchase data with demographics
- **JSON**: JSONL format customer transactions

### What You Get Backguidance along the way, but the implementation, problem-solving, and creative decisions were all mine. It's been a great learning experience combining traditional ETL processes with modern AI capabilities in a minimal way.

A FastAPI app that takes your ETL data and sends it to OpenAI for smart analysis and insights.

## What's Inside

- [Overview](#overview)
- [What It Does](#what-it-does)
- [File Structure](#file-structure)
- [Getting Started](#getting-started)
- [Setup](#setup)
- [How to Use It](#how-to-use-it)
- [API Stuff](#api-stuff)
- [Types of Analysis](#types-of-analysis)
- [Output Files](#output-files)
- [Examples](#examples)
- [Development](#development)
- [Contributing](#contributing)

## Overview

This thing basically takes your boring Excel and JSON files, feeds them to OpenAI's GPT, and gets back some pretty cool insights about your data. Perfect for when you want to understand what your data is actually telling you without doing all the manual analysis.

### What I Used
- **FastAPI** - For the web API stuff
- **OpenAI GPT** - The brain behind the analysis
- **Pandas** - For handling the data
- **Uvicorn** - To run the server

## What It Does

- Works with Excel (.xlsx) and JSON files
- Uses OpenAI's GPT to analyze your data
- Automatically saves all results as JSON files
- Gives you different types of analysis (general, business, statistical)
- Has a nice REST API you can hit from anywhere
- Auto-generated docs with Swagger UI
- Pretty fast processing

## File Structure

```
etl-llm-analyzer/
├── fastapi_llm_analyzer.py     # Main FastAPI application
├── client_example.py           # Example client for testing
├── etlpractice.ipynb          # Jupyter notebook for data exploration
├── requirements.md            # Project requirements documentation
├── api_requirements.txt       # Python dependencies
├── run_server.sh             # Server startup script
├── .env.example              # Environment configuration template
├── .gitignore               # Git ignore rules
└── file_storage/
    ├── in/                  # Input data files
    │   ├── sample_etl_data.xlsx
    │   └── sample_etl_data.json
    └── out/                 # Generated analysis files
        └── *.json          # LLM analysis results
```

## Getting Started

### What You Need
- Python 3.8 or newer
- An OpenAI API key
- Git

### Setup

1. **Grab the code:**
   ```bash
   git clone https://github.com/kelvinmcneil757/python_calculator.git
   cd python_calculator
   ```

2. **Set up your environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install the stuff:**
   ```bash
   pip install -r api_requirements.txt
   ```

4. **Add your API key:**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

## Setup

Create a `.env` file with your configuration:

```env
OPENAI_API_KEY=your_openai_api_key_here
API_HOST=0.0.0.0
API_PORT=8000
OPENAI_MODEL=gpt-4o-mini
```

## How to Use It

### Fire Up the Server

```bash
# Using the startup script
./run_server.sh

# Or manually
python -m uvicorn fastapi_llm_analyzer:app --host 0.0.0.0 --port 8000
```

Once it's running, you can hit:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/

### Try It Out

```bash
# Analyze local Excel file with business insights
curl -X GET "http://localhost:8000/analyze/local/excel?analysis_type=business_insights"

# Analyze local JSON file with statistical analysis
curl -X GET "http://localhost:8000/analyze/local/json?analysis_type=statistical"
```

## API Stuff

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `GET` | `/analyze/local/excel` | Analyze local Excel file |
| `GET` | `/analyze/local/json` | Analyze local JSON file |
| `POST` | `/analyze/upload` | Upload and analyze file |
| `POST` | `/analyze/data` | Analyze data directly |

### Query Parameters
- `analysis_type`: `general` | `business_insights` | `statistical`

## Types of Analysis

### 1. General Analysis
- Customer demographics and behavior patterns
- Purchase trends and patterns
- Geographic distribution
- Anomaly detection
- Basic business recommendations

### 2. Business Insights
- Revenue optimization opportunities
- Customer segmentation analysis
- Market expansion recommendations
- Risk assessment and mitigation
- Strategic business recommendations

### 3. Statistical Analysis
- Key statistical measures and distributions
- Correlation analysis between variables
- Outlier detection and analysis
- Statistical significance of patterns
- Predictive insights

## Output Files

Everything gets saved to `file_storage/out/` and looks like this:

```json
{
  "timestamp": "2025-09-28T22:05:23.354820",
  "filename": "excel_business_insights_20250928_220523.json",
  "analysis_results": {
    "analysis": "Detailed LLM analysis...",
    "data_summary": {
      "total_records": 5,
      "columns": [...],
      "data_types": {...},
      "missing_values": {...},
      "numeric_summary": {...}
    },
    "recommendations": null
  }
}
```

## Examples

### Sample Data
The project includes sample datasets:
- **Excel**: Customer purchase data with demographics
- **JSON**: JSONL format customer transactions

### Example Analysis Output
```bash
# Business insights for customer data
curl -X GET "http://localhost:8000/analyze/local/excel?analysis_type=business_insights"
```

**You'll get stuff like:**
- How to make more money from your data
- Customer groups based on age and location
- Where to expand your business
- What risks to watch out for

## Development

### Testing Things Out
```bash
# Test with the example client
python client_example.py

# Manual API testing
curl -X GET "http://localhost:8000/docs"
```

### Adding New Analysis Types
1. Add new prompt templates in `get_llm_analysis()`
2. Update the `analysis_type` enum in API endpoints
3. Test with sample data

### Data Format Support
- **Excel**: `.xlsx` files with pandas compatibility
- **JSON**: Standard JSON or JSONL (newline-delimited JSON)

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - do whatever you want with this code.

## Thanks To

- OpenAI for the smart AI stuff
- FastAPI team for making web APIs easy
- Pandas folks for handling all the data mess

## Need Help?

If something breaks:
- Open an issue on GitHub
- Check out the docs at http://localhost:8000/docs
- Look at `client_example.py` for examples

---

Built for fun and learning