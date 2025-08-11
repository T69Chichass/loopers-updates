# LLM-Powered Intelligent Query–Retrieval System API Documentation

## Overview

The LLM-Powered Intelligent Query–Retrieval System is a sophisticated document processing and analysis platform designed for insurance, legal, HR, and compliance domains. It uses advanced NLP techniques, semantic search, and LLM-powered analysis to provide contextual and explainable responses.

## Base URL

```
http://localhost:8000
```

## Authentication

All API endpoints require Bearer token authentication:

```
Authorization: Bearer 66c272350145dbd2c98576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4
```

## Endpoints

### 1. Health Check

**GET** `/health`

Returns the health status of all system components.

**Response:**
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

### 2. Main Query Processing

**POST** `/hackrx/run`

Process documents and answer questions using LLM-powered analysis.

**Request Body:**
```json
{
  "documents": "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D",
  "questions": [
    "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?",
    "What is the waiting period for pre-existing diseases (PED) to be covered?",
    "Does this policy cover maternity expenses, and what are the conditions?",
    "What is the waiting period for cataract surgery?",
    "Are the medical expenses for an organ donor covered under this policy?",
    "What is the No Claim Discount (NCD) offered in this policy?",
    "Is there a benefit for preventive health check-ups?",
    "How does the policy define a 'Hospital'?",
    "What is the extent of coverage for AYUSH treatments?",
    "Are there any sub-limits on room rent and ICU charges for Plan A?"
  ]
}
```

**Response:**
```json
{
  "status": "success",
  "results": [
    {
      "question": "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?",
      "answer": "The grace period for premium payment under the National Parivar Mediclaim Plus Policy is 15 days from the due date.",
      "confidence": 0.95,
      "source_sections": ["pdf_0", "pdf_1"],
      "rationale": "Based on the policy document analysis, the grace period is clearly stated as 15 days from the premium due date in Section 4.2.",
      "clause_references": ["Section 4.2", "Clause 4.2.1"],
      "processing_time": 1.23
    }
  ],
  "processing_time": 2.34,
  "document_metadata": {
    "filename": "policy.pdf",
    "file_size": 2048576,
    "file_type": "pdf",
    "pages_processed": 45,
    "sections_extracted": 23,
    "embedding_dimensions": 384,
    "processing_time": 12.34,
    "created_at": "2024-01-15T10:30:00Z"
  },
  "errors": []
}
```

### 3. Document Processing Only

**POST** `/hackrx/process-document`

Process a document and return metadata without querying.

**Request Body:**
```json
{
  "document_url": "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=..."
}
```

**Response:**
```json
{
  "status": "success",
  "metadata": {
    "filename": "policy.pdf",
    "file_size": 2048576,
    "file_type": "pdf",
    "pages_processed": 45,
    "sections_extracted": 23,
    "embedding_dimensions": 384,
    "processing_time": 12.34,
    "created_at": "2024-01-15T10:30:00Z"
  },
  "sections_count": 23
}
```

## Supported Document Formats

- **PDF** (.pdf) - Policy documents, contracts, reports
- **DOCX** (.docx) - Word documents, agreements
- **Email** (.eml) - Email communications
- **Text** (.txt) - Plain text documents

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Invalid API token"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "questions"],
      "msg": "At least one question must be provided",
      "type": "value_error"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Error processing query: Document download failed"
}
```

## Rate Limits

- Maximum 20 questions per request
- Maximum 50MB file size
- Rate limiting: 100 requests per minute per API key

## Performance Characteristics

- **Document Processing**: 2-5 seconds per document
- **Query Response**: 1-3 seconds per question
- **Embedding Generation**: 10-30 seconds for large documents
- **Memory Usage**: 2-4GB for typical insurance documents

## Example Usage

### cURL Example
```bash
curl -X POST "http://localhost:8000/hackrx/run" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer 66c272350145dbd2c98576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4" \
     -d '{
       "documents": "https://example.com/policy.pdf",
       "questions": [
         "What is the grace period for premium payment?",
         "What is the waiting period for pre-existing diseases?"
       ]
     }'
```

### Python Example
```python
import requests
import json

url = "http://localhost:8000/hackrx/run"
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer 66c272350145dbd2c98576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4"
}

data = {
    "documents": "https://example.com/policy.pdf",
    "questions": [
        "What is the grace period for premium payment?",
        "What is the waiting period for pre-existing diseases?"
    ]
}

response = requests.post(url, headers=headers, json=data)
results = response.json()

for result in results["results"]:
    print(f"Q: {result['question']}")
    print(f"A: {result['answer']}")
    print(f"Confidence: {result['confidence']}")
    print("---")
```

### JavaScript Example
```javascript
const response = await fetch('http://localhost:8000/hackrx/run', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer 66c272350145dbd2c98576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4'
    },
    body: JSON.stringify({
        documents: 'https://example.com/policy.pdf',
        questions: [
            'What is the grace period for premium payment?',
            'What is the waiting period for pre-existing diseases?'
        ]
    })
});

const results = await response.json();
console.log(results);
```

## Configuration

The system can be configured using environment variables:

- `GEMINI_API_KEY`: Google Gemini API key
- `FAISS_INDEX_PATH`: Path for FAISS index storage
- `MODEL_CACHE_DIR`: Directory for model caching
- `TEMP_DIR`: Temporary file directory
- `LOG_LEVEL`: Logging level (INFO, DEBUG, WARNING, ERROR)

## Security Considerations

1. **API Key Protection**: Keep API keys secure and rotate regularly
2. **Input Validation**: All inputs are validated and sanitized
3. **Rate Limiting**: Implemented to prevent abuse
4. **Secure Document Handling**: Temporary files are cleaned up automatically
5. **HTTPS**: Use HTTPS in production environments

## Troubleshooting

### Common Issues

1. **Document Download Failed**
   - Check if the URL is accessible
   - Verify file size is under 50MB
   - Ensure proper authentication for protected URLs

2. **Low Confidence Scores**
   - Document may not contain relevant information
   - Try rephrasing the question
   - Check document quality and formatting

3. **Slow Processing**
   - Large documents take longer to process
   - Consider preprocessing documents
   - Check system resources

4. **Authentication Errors**
   - Verify API token is correct
   - Check token expiration
   - Ensure proper Authorization header format

### Logs

Enable debug logging by setting `LOG_LEVEL=DEBUG` to get detailed information about processing steps and potential issues.
