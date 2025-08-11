#!/usr/bin/env python3
"""
Accuracy Testing Script for LLM Query System
"""

import asyncio
import json
import time
from pathlib import Path
import sys

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

from config.settings import Settings
from services.query_engine import QueryEngine
from models.request_models import DocumentData, DocumentMetadata

# Test questions with expected answers (for validation)
TEST_QUESTIONS = [
    {
        "question": "What is the grace period for premium payment?",
        "expected_keywords": ["grace period", "premium", "payment", "days"],
        "expected_confidence_min": 0.3
    },
    {
        "question": "What is the waiting period for pre-existing diseases?",
        "expected_keywords": ["waiting period", "pre-existing", "disease", "days", "months"],
        "expected_confidence_min": 0.4
    },
    {
        "question": "Does this policy cover maternity expenses?",
        "expected_keywords": ["maternity", "expenses", "covered", "excluded"],
        "expected_confidence_min": 0.6
    },
    {
        "question": "What is the No Claim Discount (NCD)?",
        "expected_keywords": ["no claim", "discount", "NCD", "percentage"],
        "expected_confidence_min": 0.2
    }
]

async def test_accuracy():
    """Test the accuracy of the query system"""
    print("🧪 Accuracy Testing for LLM Query System")
    print("=" * 60)
    
    try:
        # Load settings
        settings = Settings()
        print(f"✅ Model: {settings.gemini_model}")
        print(f"✅ Similarity Threshold: {settings.similarity_threshold}")
        print(f"✅ Context Length: {settings.max_context_length}")
        print(f"✅ Embedding Model: {settings.embedding_model}")
        
        # Initialize query engine
        print("\n🚀 Initializing Query Engine...")
        query_engine = QueryEngine()
        await query_engine.initialize()
        
        # Test with sample document data
        print("\n📄 Testing with sample document...")
        
        # Create mock document data for testing with sample insurance content
        metadata = DocumentMetadata(
            filename="test_accuracy.pdf",
            file_size=1024,
            file_type="pdf",
            pages_processed=1,
            sections_extracted=10,
            embedding_dimensions=settings.embedding_dimension,
            processing_time=1.0,
            created_at="2025-01-10T12:00:00"
        )
        
        # Create sample insurance document sections
        from models.request_models import DocumentSection
        
        sample_sections = [
            DocumentSection(
                id="section_1",
                content="Grace Period: The policyholder has a 15-day grace period for premium payment after the due date. During this period, the policy remains in force.",
                page_number=1,
                section_type="terms",
                confidence=0.95
            ),
            DocumentSection(
                id="section_2", 
                content="Waiting Period: Pre-existing diseases are covered after a waiting period of 48 months from the policy start date. This waiting period applies to all pre-existing conditions.",
                page_number=2,
                section_type="coverage",
                confidence=0.95
            ),
            DocumentSection(
                id="section_3",
                content="Maternity Coverage: This policy covers maternity expenses up to Rs. 50,000. The coverage includes normal delivery, cesarean section, and complications during pregnancy.",
                page_number=3,
                section_type="benefits",
                confidence=0.95
            ),
            DocumentSection(
                id="section_4",
                content="No Claim Discount (NCD): Policyholders receive a 10% discount on renewal premium for each claim-free year, up to a maximum of 50% discount after 5 claim-free years.",
                page_number=4,
                section_type="discounts",
                confidence=0.95
            ),
            DocumentSection(
                id="section_5",
                content="Hospital Definition: A hospital is defined as any institution established for in-patient care and day care treatment of illness and/or injuries.",
                page_number=5,
                section_type="definitions",
                confidence=0.95
            )
        ]
        
        document_data = DocumentData(
            metadata=metadata,
            sections=sample_sections
        )
        
        # Test each question
        results = []
        total_confidence = 0
        questions_tested = 0
        
        for i, test_case in enumerate(TEST_QUESTIONS, 1):
            print(f"\n📝 Testing Question {i}: {test_case['question']}")
            
            try:
                # Process the question
                start_time = time.time()
                result = await query_engine.process_question(
                    test_case['question'], 
                    document_data
                )
                processing_time = time.time() - start_time
                
                # Analyze results
                confidence = result.confidence
                total_confidence += confidence
                questions_tested += 1
                
                # Check if answer contains expected keywords
                answer_lower = result.answer.lower()
                keyword_matches = sum(1 for keyword in test_case['expected_keywords'] 
                                    if keyword.lower() in answer_lower)
                keyword_score = keyword_matches / len(test_case['expected_keywords'])
                
                # Determine accuracy score
                if confidence >= test_case['expected_confidence_min']:
                    accuracy_score = "✅ Good"
                elif confidence >= test_case['expected_confidence_min'] * 0.7:
                    accuracy_score = "⚠️  Fair"
                else:
                    accuracy_score = "❌ Poor"
                
                print(f"   Confidence: {confidence:.2f}")
                print(f"   Keyword Match: {keyword_score:.2f}")
                print(f"   Processing Time: {processing_time:.2f}s")
                print(f"   Accuracy: {accuracy_score}")
                
                results.append({
                    "question": test_case['question'],
                    "confidence": confidence,
                    "keyword_score": keyword_score,
                    "processing_time": processing_time,
                    "accuracy_score": accuracy_score
                })
                
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
                results.append({
                    "question": test_case['question'],
                    "confidence": 0.0,
                    "keyword_score": 0.0,
                    "processing_time": 0.0,
                    "accuracy_score": "❌ Error"
                })
        
        # Calculate overall accuracy metrics
        if questions_tested > 0:
            avg_confidence = total_confidence / questions_tested
            avg_keyword_score = sum(r['keyword_score'] for r in results) / len(results)
            
            print(f"\n📊 ACCURACY SUMMARY:")
            print(f"   Average Confidence: {avg_confidence:.2f}")
            print(f"   Average Keyword Match: {avg_keyword_score:.2f}")
            print(f"   Questions Tested: {questions_tested}")
            
            # Overall accuracy assessment
            if avg_confidence >= 0.7 and avg_keyword_score >= 0.6:
                overall_accuracy = "🟢 EXCELLENT"
            elif avg_confidence >= 0.5 and avg_keyword_score >= 0.4:
                overall_accuracy = "🟡 GOOD"
            elif avg_confidence >= 0.3 and avg_keyword_score >= 0.2:
                overall_accuracy = "🟠 FAIR"
            else:
                overall_accuracy = "🔴 NEEDS IMPROVEMENT"
            
            print(f"   Overall Accuracy: {overall_accuracy}")
            
            # Save detailed results
            results_file = "accuracy_test_results.json"
            with open(results_file, 'w') as f:
                json.dump({
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "model": settings.gemini_model,
                    "settings": {
                        "similarity_threshold": settings.similarity_threshold,
                        "max_context_length": settings.max_context_length,
                        "embedding_model": settings.embedding_model
                    },
                    "summary": {
                        "avg_confidence": avg_confidence,
                        "avg_keyword_score": avg_keyword_score,
                        "questions_tested": questions_tested,
                        "overall_accuracy": overall_accuracy
                    },
                    "detailed_results": results
                }, f, indent=2)
            
            print(f"\n💾 Detailed results saved to: {results_file}")
            
            return avg_confidence >= 0.5  # Return True if accuracy is acceptable
            
        else:
            print("❌ No questions were successfully tested")
            return False
            
    except Exception as e:
        print(f"❌ Accuracy test failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_accuracy())
    if success:
        print("\n🎉 Accuracy test completed successfully!")
    else:
        print("\n❌ Accuracy test needs improvement!")
        sys.exit(1)
