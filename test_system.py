#!/usr/bin/env python3
"""
Test script for the LLM-Powered Intelligent Query–Retrieval System
"""

import asyncio
import json
import logging
from typing import Dict, Any

from models.request_models import QueryRequest
from services.document_processor import DocumentProcessor
from services.query_engine import QueryEngine
from config.settings import Settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_system():
    """Test the complete system with sample data"""
    
    # Sample request data (matching the provided example)
    sample_request = {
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
    
    try:
        logger.info("Starting system test...")
        
        # Initialize services
        document_processor = DocumentProcessor()
        query_engine = QueryEngine()
        
        await document_processor.initialize()
        await query_engine.initialize()
        
        # Process document
        logger.info("Processing document...")
        document_data = await document_processor.process_document(sample_request["documents"])
        
        logger.info(f"Document processed: {len(document_data.sections)} sections extracted")
        
        # Process questions
        logger.info("Processing questions...")
        results = []
        
        for question in sample_request["questions"]:
            result = await query_engine.process_question(question, document_data)
            results.append(result)
            logger.info(f"Processed: {question[:50]}...")
        
        # Create response
        response = {
            "status": "success",
            "results": [result.dict() for result in results],
            "processing_time": sum(r.processing_time for r in results),
            "document_metadata": document_data.metadata.dict(),
            "errors": []
        }
        
        # Save results
        with open("test_results.json", "w") as f:
            json.dump(response, f, indent=2, default=str)
        
        logger.info("Test completed successfully!")
        logger.info(f"Results saved to test_results.json")
        
        # Print summary
        print("\n" + "="*80)
        print("SYSTEM TEST SUMMARY")
        print("="*80)
        print(f"Document processed: {document_data.metadata.filename}")
        print(f"Sections extracted: {len(document_data.sections)}")
        print(f"Questions processed: {len(results)}")
        print(f"Total processing time: {response['processing_time']:.2f} seconds")
        print(f"Average confidence: {sum(r.confidence for r in results)/len(results):.2f}")
        print("="*80)
        
        # Show sample results
        print("\nSAMPLE RESULTS:")
        for i, result in enumerate(results[:3], 1):
            print(f"\n{i}. Question: {result.question[:60]}...")
            print(f"   Answer: {result.answer[:100]}...")
            print(f"   Confidence: {result.confidence:.2f}")
            print(f"   Processing time: {result.processing_time:.2f}s")
        
        return response
        
    except Exception as e:
        logger.error(f"Test failed: {str(e)}")
        raise

async def test_without_gemini():
    """Test the system in fallback mode without Gemini API"""
    
    logger.info("Testing system in fallback mode (without Gemini API)...")
    
    # Create a simple test document
    test_document = """
    National Parivar Mediclaim Plus Policy
    
    Section 4.2 - Premium Payment
    The grace period for premium payment is 15 days from the due date. If the premium is not paid within the grace period, the policy will lapse.
    
    Section 5.1 - Waiting Periods
    Pre-existing diseases (PED) have a waiting period of 48 months from the policy inception date.
    
    Section 5.2 - Specific Waiting Periods
    Cataract surgery has a waiting period of 24 months from the policy inception date.
    
    Section 6.1 - Maternity Coverage
    This policy does not cover maternity expenses.
    
    Section 7.1 - Organ Donor Coverage
    Medical expenses for organ donor are covered up to 10% of the sum insured.
    
    Section 8.1 - No Claim Discount
    No Claim Discount (NCD) of 5% to 50% is offered based on claim-free years.
    
    Section 9.1 - Preventive Health Check-up
    Annual preventive health check-up benefit of Rs. 5,000 is provided.
    
    Section 10.1 - Hospital Definition
    A 'Hospital' is defined as any institution established for in-patient care and day care treatment.
    
    Section 11.1 - AYUSH Coverage
    AYUSH treatments are covered up to 25% of the sum insured.
    
    Section 12.1 - Room Rent Limits
    For Plan A, room rent and ICU charges have sub-limits of Rs. 5,000 per day.
    """
    
    # Create mock document data
    from models.request_models import DocumentSection, DocumentMetadata, DocumentData
    from datetime import datetime
    
    sections = [
        DocumentSection(
            id="test_1",
            content=test_document,
            page_number=1,
            section_type="body",
            confidence=0.9,
            metadata={"source": "test"}
        )
    ]
    
    metadata = DocumentMetadata(
        filename="test_policy.txt",
        file_size=len(test_document),
        file_type="txt",
        pages_processed=1,
        sections_extracted=1,
        embedding_dimensions=384,
        processing_time=0.1,
        created_at=datetime.now()
    )
    
    document_data = DocumentData(
        sections=sections,
        embeddings=None,
        metadata=metadata,
        faiss_index=None
    )
    
    # Test questions
    test_questions = [
        "What is the grace period for premium payment?",
        "What is the waiting period for pre-existing diseases?",
        "Does this policy cover maternity expenses?",
        "What is the waiting period for cataract surgery?",
        "Are organ donor expenses covered?"
    ]
    
    # Initialize query engine
    query_engine = QueryEngine()
    await query_engine.initialize()
    
    # Process questions
    results = []
    for question in test_questions:
        result = await query_engine.process_question(question, document_data)
        results.append(result)
        print(f"\nQ: {question}")
        print(f"A: {result.answer}")
        print(f"Confidence: {result.confidence:.2f}")
    
    return results

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "fallback":
        # Test without Gemini
        asyncio.run(test_without_gemini())
    else:
        # Test with full system
        asyncio.run(test_system())
