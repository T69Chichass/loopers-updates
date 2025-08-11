# Quick Start Guide

## LLM-Powered Intelligent Query–Retrieval System

This guide will help you get the system up and running quickly.

## Prerequisites

- Python 3.11 or higher
- 4GB+ RAM
- Internet connection for model downloads
- Google Gemini API key (optional, for enhanced LLM capabilities)

## Installation

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd hloopers

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file in the project root:

```bash
# Copy example configuration
cp env_example.txt .env

# Edit .env file with your settings
# Add your Gemini API key if you have one
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Create Required Directories

```bash
mkdir -p embeddings models temp
```

## Running the System

### Option 1: Direct Python Execution

```bash
# Start the server
python main.py

# Or using uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Option 2: Docker (Recommended)

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or run with Docker directly
docker build -t llm-query-system .
docker run -p 8000:8000 -e GEMINI_API_KEY=your_key llm-query-system
```

## Testing the System

### 1. Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "services": {
    "document_processor": "ready",
    "query_engine": "ready",
    "embedding_model": "ready"
  }
}
```

### 2. Test with Sample Data

```bash
# Run the test script
python test_system.py

# Or test without Gemini API
python test_system.py fallback
```

### 3. API Test

```bash
curl -X POST "http://localhost:8000/hackrx/run" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer 66c272350145dbd2c98576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4" \
     -d '{
       "documents": "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D",
       "questions": [
         "What is the grace period for premium payment?",
         "What is the waiting period for pre-existing diseases?"
       ]
     }'
```

## System Architecture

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

## Key Features

- **Multi-format Support**: PDF, DOCX, Email, Text
- **Semantic Search**: FAISS-based similarity search
- **LLM Integration**: Google Gemini for contextual analysis
- **Explainable AI**: Confidence scores and rationale
- **Structured Output**: JSON responses with metadata
- **Real-time Processing**: Fast query response times

## Performance Expectations

- **First Run**: 2-5 minutes (model downloads)
- **Document Processing**: 2-5 seconds per document
- **Query Response**: 1-3 seconds per question
- **Memory Usage**: 2-4GB for typical documents

## Troubleshooting

### Common Issues

1. **Model Download Fails**
   ```bash
   # Clear model cache and retry
   rm -rf models/*
   python main.py
   ```

2. **Memory Issues**
   ```bash
   # Reduce batch size in config/settings.py
   batch_size: int = 16  # Instead of 32
   ```

3. **Port Already in Use**
   ```bash
   # Use different port
   uvicorn main:app --port 8001
   ```

4. **Docker Issues**
   ```bash
   # Clean and rebuild
   docker-compose down
   docker system prune -f
   docker-compose up --build
   ```

### Logs

Enable debug logging:
```bash
export LOG_LEVEL=DEBUG
python main.py
```

## Next Steps

1. **Customize Configuration**: Edit `config/settings.py` for your needs
2. **Add Authentication**: Implement your own token validation
3. **Scale Up**: Add Redis for caching, load balancers for multiple instances
4. **Monitor**: Add logging and monitoring solutions
5. **Deploy**: Use Docker Compose or Kubernetes for production

## Support

- Check the `API_DOCUMENTATION.md` for detailed API reference
- Review `README.md` for comprehensive system overview
- Run `python test_system.py` for system validation

## License

This project is licensed under the MIT License - see the LICENSE file for details.
