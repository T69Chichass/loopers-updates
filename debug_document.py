import asyncio
import logging
from services.document_processor import DocumentProcessor
from services.query_engine import QueryEngine
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def debug_document():
    """Debug the document content to see what patterns we can find"""
    
    # Initialize services
    doc_processor = DocumentProcessor()
    await doc_processor.initialize()
    
    # Process the document
    document_url = "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D"
    
    print("Processing document...")
    document_data = await doc_processor.process_document(document_url)
    
    print(f"Document processed: {len(document_data.sections)} sections")
    
    # Search for specific terms
    all_text = " ".join([section.content for section in document_data.sections])
    
    print("\n=== SEARCHING FOR SPECIFIC TERMS ===")
    
    # Grace period patterns
    grace_patterns = [
        r'grace period[:\s]*(\d+)\s*(?:days?|weeks?|months?)',
        r'(\d+)\s*(?:days?|weeks?|months?)\s*grace',
        r'grace[:\s]*(\d+)\s*(?:days?|weeks?|months?)',
        r'thirty\s*days?\s*grace',
        r'grace\s*period\s*of\s*(\d+)',
        r'(\d+)\s*days?\s*after\s*the\s*due\s*date',
        r'premium\s*payment.*?(\d+)\s*days?',
        r'(\d+)\s*days?\s*grace\s*period',
        r'grace.*?(\d+)\s*days?',
        r'(\d+)\s*days?.*?grace',
        r'premium.*?(\d+)\s*days?',
        r'(\d+)\s*days?.*?premium',
        r'thirty\s*days?',
        r'30\s*days?'
    ]
    
    print("\n--- GRACE PERIOD SEARCH ---")
    for pattern in grace_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        if matches:
            print(f"Pattern '{pattern}' found: {matches}")
    
    # Pre-existing patterns
    pre_existing_patterns = [
        r'waiting period[:\s]*(\d+)\s*(?:days?|weeks?|months?)',
        r'(\d+)\s*(?:days?|weeks?|months?)\s*waiting',
        r'thirty-six\s*(?:months?|years?)',
        r'36\s*(?:months?|years?)',
        r'pre-existing.*?(\d+)\s*(?:months?|years?)',
        r'(\d+)\s*months?\s*of\s*continuous\s*coverage',
        r'pre-existing\s*diseases.*?(\d+)\s*months?',
        r'(\d+)\s*months?\s*from\s*the\s*first\s*policy'
    ]
    
    print("\n--- PRE-EXISTING WAITING PERIOD SEARCH ---")
    for pattern in pre_existing_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        if matches:
            print(f"Pattern '{pattern}' found: {matches}")
    
    # Maternity patterns
    maternity_patterns = [
        r'maternity.*?(\d+)\s*(?:months?|years?)',
        r'(\d+)\s*(?:months?|years?).*?maternity',
        r'female.*?(\d+)\s*(?:months?|years?)',
        r'(\d+)\s*(?:months?|years?).*?female',
        r'(\d+)\s*months?\s*continuously\s*covered',
        r'continuously\s*covered.*?(\d+)\s*months?',
        r'childbirth.*?(\d+)\s*months?',
        r'(\d+)\s*months?.*?childbirth'
    ]
    
    print("\n--- MATERNITY SEARCH ---")
    for pattern in maternity_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        if matches:
            print(f"Pattern '{pattern}' found: {matches}")
    
    # Cataract patterns
    cataract_patterns = [
        r'cataract.*?(\d+)\s*(?:months?|years?)',
        r'(\d+)\s*(?:months?|years?).*?cataract',
        r'two\s*(?:years?|months?).*?cataract',
        r'cataract.*?two\s*(?:years?|months?)',
        r'(\d+)\s*years?\s*waiting.*?cataract',
        r'cataract.*?(\d+)\s*years?\s*waiting'
    ]
    
    print("\n--- CATARACT SEARCH ---")
    for pattern in cataract_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        if matches:
            print(f"Pattern '{pattern}' found: {matches}")
    
    # NCD patterns
    ncd_patterns = [
        r'(\d+)%\s*no claim',
        r'no claim.*?(\d+)%',
        r'ncd.*?(\d+)%',
        r'(\d+)%.*?ncd',
        r'(\d+)%\s*on\s*the\s*base\s*premium',
        r'base\s*premium.*?(\d+)%',
        r'(\d+)%\s*discount.*?renewal'
    ]
    
    print("\n--- NCD SEARCH ---")
    for pattern in ncd_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        if matches:
            print(f"Pattern '{pattern}' found: {matches}")
    
    # Hospital definition patterns
    hospital_patterns = [
        r'(\d+)\s*inpatient\s*beds',
        r'(\d+)\s*beds.*?inpatient',
        r'(\d+)\s*beds.*?hospital',
        r'(\d+)\s*beds.*?towns.*?below.*?ten\s*lakhs',
        r'(\d+)\s*beds.*?all\s*other\s*places'
    ]
    
    print("\n--- HOSPITAL DEFINITION SEARCH ---")
    for pattern in hospital_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        if matches:
            print(f"Pattern '{pattern}' found: {matches}")
    
    # Room rent patterns
    room_patterns = [
        r'room rent.*?(\d+)%',
        r'(\d+)%.*?room rent',
        r'icu.*?(\d+)%',
        r'(\d+)%.*?icu',
        r'daily\s*room\s*rent.*?(\d+)%',
        r'(\d+)%.*?daily\s*room\s*rent',
        r'(\d+)%.*?sum\s*insured.*?room'
    ]
    
    print("\n--- ROOM RENT SEARCH ---")
    for pattern in room_patterns:
        matches = re.findall(pattern, all_text, re.IGNORECASE)
        if matches:
            print(f"Pattern '{pattern}' found: {matches}")
    
    # General term search
    print("\n--- GENERAL TERM SEARCH ---")
    terms = ['grace', 'pre-existing', 'maternity', 'cataract', 'ncd', 'hospital', 'ayush', 'room rent', 'icu', 'health check']
    for term in terms:
        if term in all_text.lower():
            print(f"Found '{term}' in document")
            # Find context around the term
            index = all_text.lower().find(term)
            start = max(0, index - 100)
            end = min(len(all_text), index + 100)
            context = all_text[start:end]
            print(f"Context: ...{context}...")
    
    print("\n=== DOCUMENT ANALYSIS COMPLETE ===")

if __name__ == "__main__":
    asyncio.run(debug_document())
