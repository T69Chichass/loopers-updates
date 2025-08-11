# LLM-Powered Intelligent Query–Retrieval System

An advanced document processing and query retrieval system designed for insurance, legal, HR, and compliance domains. The system uses semantic search, embeddings, and LLM-powered analysis to provide contextual and explainable responses.

## Features

- **Multi-format Document Processing**: PDF, DOCX, and email documents
- **Semantic Search**: FAISS-based embeddings for efficient retrieval
- **Contextual Analysis**: Gemini 1.5 Pro-powered decision making with explainable rationale
- **Structured Output**: JSON responses with confidence scores
- **Real-time Processing**: Fast query processing with optimized pipelines

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Document      │    │   Semantic      │    │   Query         │
│   Processor     │───▶│   Search        │───▶│   Engine        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Embeddings    │    │   FAISS Index   │    │   Gemini LLM    │
│   Generator     │    │   Storage       │    │   Analysis      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## API Endpoint

**POST** `/hackrx/run`

### Request Format
```json
{
    "documents": "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=...",
    "questions": [
        "What is the grace period for premium payment?",
        "What is the waiting period for pre-existing diseases?"
    ]
}
```

### Response Format
```json
{
    "status": "success",
    "results": [
        {
            "question": "What is the grace period for premium payment?",
            "answer": "15 days from the due date",
            "confidence": 0.95,
            "source_sections": ["Section 4.2 - Premium Payment"],
            "rationale": "Based on policy document analysis...",
            "clause_references": ["Clause 4.2.1", "Clause 4.2.3"]
        }
    ],
    "processing_time": 2.34,
    "document_metadata": {
        "pages_processed": 45,
        "sections_extracted": 23,
        "embedding_dimensions": 768
    }
}
```

## Installation

### Quick Start (Recommended)
```bash
# Windows
start.bat

# Linux/Mac
chmod +x start.sh
./start.sh

# Or manually
python startup.py
```

### Manual Installation
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up API keys (see Configuration section)
4. Run the server: `python main.py`

## Usage

```bash
# Start the server
uvicorn main:app --host 0.0.0.0 --port 8000

# Test the API
curl -X POST "http://localhost:8000/hackrx/run" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -d @request.json
```

## Configuration

### API Keys Setup
The system uses a separate configuration file for API keys to avoid corruption issues:

1. **Copy the template file:**
   ```bash
   cp config/api_keys_template.py config/api_keys.py
   ```

2. **Edit `config/api_keys.py` and add your API keys:**
   ```python
       # Gemini 1.5 Pro API Configuration
    GEMINI_API_KEY = "your-actual-gemini-api-key"
   
   # API Token for authentication  
   API_TOKEN = "your-actual-api-token"
   ```

3. **Get Your Gemini 1.5 Pro API Key:**
   - Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key
   - Copy it to your `config/api_keys.py` file
   - Note: This system uses Gemini 1.5 Pro for advanced document analysis

4. **Generate API Token:**
   ```python
   import secrets
   print(secrets.token_hex(32))
   ```

### Environment Variables (Optional)
You can also use environment variables as fallback:
```
GEMINI_API_KEY=your_gemini_api_key
FAISS_INDEX_PATH=./embeddings/
MODEL_CACHE_DIR=./models/
```

## Performance

- Document processing: ~2-5 seconds per document
- Query response: ~1-3 seconds per question
- Embedding generation: ~10-30 seconds for large documents
- Memory usage: ~2-4GB for typical insurance documents

## Security

- API key authentication
- Input validation and sanitization
- Rate limiting
- Secure document handling
