#!/usr/bin/env python3
"""
Test script for Gemini 2.5 Pro integration
"""

import asyncio
import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

from config.settings import Settings
from services.query_engine import QueryEngine

async def test_gemini_2_5():
    """Test Gemini 2.5 Pro integration"""
    print("🧪 Testing Gemini 2.5 Pro Integration")
    print("=" * 50)
    
    try:
        # Load settings
        settings = Settings()
        print(f"✅ Settings loaded")
        print(f"🔧 Model: {settings.gemini_model}")
        print(f"🌡️  Temperature: {settings.gemini_temperature}")
        print(f"📝 Max Tokens: {settings.gemini_max_tokens}")
        
        # Check API key
        if not settings.gemini_api_key or settings.gemini_api_key == "your-gemini-api-key-here":
            print("❌ Gemini API key not configured")
            return False
        
        print(f"🔑 API Key: {settings.gemini_api_key[:10]}...")
        
        # Initialize query engine
        print("\n🚀 Initializing Query Engine...")
        query_engine = QueryEngine()
        await query_engine.initialize()
        
        if query_engine.llm:
            print("✅ Gemini 2.5 Pro initialized successfully")
            
            # Test with a simple question
            print("\n📝 Testing with sample question...")
            test_question = "What is the grace period for premium payment?"
            test_context = """
            Section 4.2 - Premium Payment:
            The policyholder must pay the premium within 15 days of the due date. 
            This grace period allows for late payments without policy cancellation.
            
            Section 4.3 - Late Payment:
            If premium is not paid within the grace period, the policy may be cancelled.
            """
            
            # Create a mock document data
            from models.request_models import DocumentData, DocumentMetadata
            metadata = DocumentMetadata(
                filename="test.pdf",
                file_size=1024,
                file_type="pdf",
                pages_processed=1,
                sections_extracted=2,
                embedding_dimensions=384,
                processing_time=1.0,
                created_at="2025-01-10T12:00:00"
            )
            
            document_data = DocumentData(
                metadata=metadata,
                sections=[]
            )
            
            # Test the answer generation
            answer, confidence, rationale, clause_refs = await query_engine._generate_answer(
                test_question, 
                [], 
                document_data
            )
            
            print(f"\n📋 Test Results:")
            print(f"Question: {test_question}")
            print(f"Answer: {answer}")
            print(f"Confidence: {confidence}")
            print(f"Rationale: {rationale}")
            print(f"Clause Refs: {clause_refs}")
            
            return True
        else:
            print("❌ Gemini 2.5 Pro not initialized")
            return False
            
    except Exception as e:
        print(f"❌ Error testing Gemini 2.5 Pro: {str(e)}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_gemini_2_5())
    if success:
        print("\n🎉 Gemini 2.5 Pro integration test passed!")
    else:
        print("\n❌ Gemini 2.5 Pro integration test failed!")
        sys.exit(1)
