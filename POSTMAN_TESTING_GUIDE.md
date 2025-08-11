# Postman Testing Guide for LLM-Powered Intelligent Query–Retrieval System

## 🚀 Quick Setup

### 1. Import Collection
1. Open Postman
2. Click **Import** button
3. Copy and paste the collection JSON below
4. Click **Import**

### 2. Environment Setup
1. Create a new environment called "LLM Query System"
2. Add these variables:
   - `base_url`: `http://localhost:8000`
   - `auth_token`: `66c272350145dbd2c98576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4`
   - `document_url`: `https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D`

---

## 📋 Test Steps

### Step 1: Health Check
**Request**: `GET {{base_url}}/health`

**Headers**:
```
Content-Type: application/json
```

**Expected Response**:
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

**Test Script**:
```javascript
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("Response has healthy status", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.status).to.eql("healthy");
});

pm.test("All services are ready", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.services.document_processor).to.eql("ready");
    pm.expect(jsonData.services.query_engine).to.eql("ready");
    pm.expect(jsonData.services.embedding_model).to.eql("ready");
});
```

---

### Step 2: Single Question Test
**Request**: `POST {{base_url}}/hackrx/run`

**Headers**:
```
Content-Type: application/json
Authorization: Bearer {{auth_token}}
```

**Body** (raw JSON):
```json
{
  "documents": "{{document_url}}",
  "questions": [
    "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?"
  ]
}
```

**Expected Response Structure**:
```json
{
  "status": "success",
  "results": [
    {
      "question": "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?",
      "answer": "...",
      "confidence": 0.8,
      "source_sections": ["pdf_21", "pdf_137"],
      "rationale": "...",
      "clause_references": ["Grace Period Section"],
      "processing_time": 0.5
    }
  ],
  "processing_time": 15.2,
  "document_metadata": {
    "filename": "tmpxxx.pdf",
    "file_size": 704602,
    "file_type": "pdf",
    "pages_processed": 1,
    "sections_extracted": 189,
    "embedding_dimensions": 384,
    "processing_time": 15.1,
    "created_at": "2025-08-10T22:06:39.902718"
  },
  "errors": []
}
```

**Test Script**:
```javascript
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("Response has success status", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.status).to.eql("success");
});

pm.test("Results array exists", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.results).to.be.an('array');
    pm.expect(jsonData.results.length).to.be.greaterThan(0);
});

pm.test("First result has required fields", function () {
    var jsonData = pm.response.json();
    var firstResult = jsonData.results[0];
    pm.expect(firstResult).to.have.property('question');
    pm.expect(firstResult).to.have.property('answer');
    pm.expect(firstResult).to.have.property('confidence');
    pm.expect(firstResult).to.have.property('source_sections');
    pm.expect(firstResult).to.have.property('rationale');
    pm.expect(firstResult).to.have.property('clause_references');
    pm.expect(firstResult).to.have.property('processing_time');
});

pm.test("Confidence score is between 0 and 1", function () {
    var jsonData = pm.response.json();
    var confidence = jsonData.results[0].confidence;
    pm.expect(confidence).to.be.at.least(0);
    pm.expect(confidence).to.be.at.most(1);
});

pm.test("Document metadata exists", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.document_metadata).to.be.an('object');
    pm.expect(jsonData.document_metadata.filename).to.be.a('string');
    pm.expect(jsonData.document_metadata.file_size).to.be.a('number');
});
```

---

### Step 3: Multiple Questions Test
**Request**: `POST {{base_url}}/hackrx/run`

**Headers**:
```
Content-Type: application/json
Authorization: Bearer {{auth_token}}
```

**Body** (raw JSON):
```json
{
  "documents": "{{document_url}}",
  "questions": [
    "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?",
    "What is the waiting period for pre-existing diseases (PED) to be covered?",
    "Does this policy cover maternity expenses, and what are the conditions?",
    "What is the waiting period for cataract surgery?",
    "Are the medical expenses for an organ donor covered under this policy?"
  ]
}
```

**Test Script**:
```javascript
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("All questions have answers", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.results.length).to.eql(5);
    
    jsonData.results.forEach(function(result, index) {
        pm.expect(result.answer).to.not.be.empty;
        pm.expect(result.confidence).to.be.at.least(0);
        pm.expect(result.confidence).to.be.at.most(1);
    });
});

pm.test("Processing time is reasonable", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.processing_time).to.be.lessThan(60); // Should complete within 60 seconds
});
```

---

### Step 4: Authentication Test (Invalid Token)
**Request**: `POST {{base_url}}/hackrx/run`

**Headers**:
```
Content-Type: application/json
Authorization: Bearer invalid_token_123
```

**Body** (raw JSON):
```json
{
  "documents": "{{document_url}}",
  "questions": [
    "What is the grace period for premium payment?"
  ]
}
```

**Expected Response**: `401 Unauthorized`

**Test Script**:
```javascript
pm.test("Status code is 401", function () {
    pm.response.to.have.status(401);
});
```

---

### Step 5: Invalid Request Test
**Request**: `POST {{base_url}}/hackrx/run`

**Headers**:
```
Content-Type: application/json
Authorization: Bearer {{auth_token}}
```

**Body** (raw JSON):
```json
{
  "documents": "",
  "questions": []
}
```

**Expected Response**: `422 Unprocessable Entity`

**Test Script**:
```javascript
pm.test("Status code is 422", function () {
    pm.response.to.have.status(422);
});
```

---

## 📦 Postman Collection JSON

```json
{
  "info": {
    "name": "LLM Query System API",
    "description": "Collection for testing LLM-Powered Intelligent Query–Retrieval System",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "variable": [
    {
      "key": "base_url",
      "value": "http://localhost:8000"
    },
    {
      "key": "auth_token",
      "value": "66c272350145dbd2c98576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4"
    },
    {
      "key": "document_url",
      "value": "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D"
    }
  ],
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "url": {
          "raw": "{{base_url}}/health",
          "host": ["{{base_url}}"],
          "path": ["health"]
        }
      },
      "response": []
    },
    {
      "name": "Single Question Test",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer {{auth_token}}"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"documents\": \"{{document_url}}\",\n  \"questions\": [\n    \"What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?\"\n  ]\n}"
        },
        "url": {
          "raw": "{{base_url}}/hackrx/run",
          "host": ["{{base_url}}"],
          "path": ["hackrx", "run"]
        }
      },
      "response": []
    },
    {
      "name": "Multiple Questions Test",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer {{auth_token}}"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"documents\": \"{{document_url}}\",\n  \"questions\": [\n    \"What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?\",\n    \"What is the waiting period for pre-existing diseases (PED) to be covered?\",\n    \"Does this policy cover maternity expenses, and what are the conditions?\",\n    \"What is the waiting period for cataract surgery?\",\n    \"Are the medical expenses for an organ donor covered under this policy?\"\n  ]\n}"
        },
        "url": {
          "raw": "{{base_url}}/hackrx/run",
          "host": ["{{base_url}}"],
          "path": ["hackrx", "run"]
        }
      },
      "response": []
    },
    {
      "name": "Authentication Test (Invalid Token)",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer invalid_token_123"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"documents\": \"{{document_url}}\",\n  \"questions\": [\n    \"What is the grace period for premium payment?\"\n  ]\n}"
        },
        "url": {
          "raw": "{{base_url}}/hackrx/run",
          "host": ["{{base_url}}"],
          "path": ["hackrx", "run"]
        }
      },
      "response": []
    },
    {
      "name": "Invalid Request Test",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          },
          {
            "key": "Authorization",
            "value": "Bearer {{auth_token}}"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"documents\": \"\",\n  \"questions\": []\n}"
        },
        "url": {
          "raw": "{{base_url}}/hackrx/run",
          "host": ["{{base_url}}"],
          "path": ["hackrx", "run"]
        }
      },
      "response": []
    }
  ]
}
```

---

## 🎯 Testing Checklist

### ✅ Pre-Testing Setup
- [ ] Server is running on `http://localhost:8000`
- [ ] Postman collection imported
- [ ] Environment variables set
- [ ] `.env` file created with Gemini API key

### ✅ Health Check
- [ ] GET `/health` returns 200
- [ ] All services show "ready" status
- [ ] Response time < 1 second

### ✅ Authentication
- [ ] Valid token returns 200
- [ ] Invalid token returns 401
- [ ] Missing token returns 401

### ✅ Single Question
- [ ] POST `/hackrx/run` with 1 question
- [ ] Response contains all required fields
- [ ] Confidence score between 0-1
- [ ] Processing time reasonable (< 30 seconds)

### ✅ Multiple Questions
- [ ] POST `/hackrx/run` with 5 questions
- [ ] All questions get answers
- [ ] Response structure consistent
- [ ] Total processing time reasonable

### ✅ Error Handling
- [ ] Invalid request returns 422
- [ ] Empty questions array handled
- [ ] Invalid document URL handled
- [ ] Malformed JSON handled

### ✅ Performance
- [ ] Response times consistent
- [ ] Memory usage stable
- [ ] No memory leaks after multiple requests

---

## 🔧 Troubleshooting

### Common Issues:
1. **Connection Refused**: Make sure server is running
2. **401 Unauthorized**: Check Bearer token
3. **422 Validation Error**: Check request body format
4. **Timeout**: Large documents may take longer
5. **Memory Issues**: Restart server if needed

### Performance Tips:
- Test with smaller documents first
- Use fewer questions for initial testing
- Monitor server logs for errors
- Check system resources during testing

---

## 📊 Expected Response Times

| Test Type | Expected Time | Max Time |
|-----------|---------------|----------|
| Health Check | < 1s | 2s |
| Single Question | 10-20s | 30s |
| Multiple Questions (5) | 15-30s | 45s |
| Large Document | 20-40s | 60s |

---

## 🎉 Success Criteria

Your API is working correctly if:
- ✅ All health checks pass
- ✅ Authentication works properly
- ✅ Questions get meaningful answers
- ✅ Confidence scores are reasonable
- ✅ Response times are acceptable
- ✅ Error handling works as expected

**Happy Testing! 🚀**
