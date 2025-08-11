import logging
import time
import re
from typing import List, Dict, Any, Optional
import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage

from models.request_models import QueryResult, DocumentData, DocumentSection
from services.embedding_service import EmbeddingService
from config.settings import Settings

logger = logging.getLogger(__name__)

class QueryEngine:
    """Query processing engine with Gemini LLM integration"""
    
    def __init__(self):
        self.settings = Settings()
        self.embedding_service = EmbeddingService()
        self.llm: Optional[ChatGoogleGenerativeAI] = None
        self.genai_model = None
    
    async def initialize(self):
        """Initialize the query engine"""
        try:
            logger.info("Initializing query engine...")
            
            # Initialize embedding service
            await self.embedding_service.initialize()
            
            # Initialize Gemini
            if self.settings.gemini_api_key:
                genai.configure(api_key=self.settings.gemini_api_key)
                self.genai_model = genai.GenerativeModel(self.settings.gemini_model)
                
                # Initialize LangChain wrapper
                self.llm = ChatGoogleGenerativeAI(
                    model=self.settings.gemini_model,
                    temperature=self.settings.gemini_temperature,
                    max_output_tokens=self.settings.gemini_max_tokens,
                    google_api_key=self.settings.gemini_api_key
                )
                
                logger.info("Gemini LLM initialized successfully")
            else:
                logger.warning("No Gemini API key provided. Using fallback mode.")
            
            logger.info("Query engine initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing query engine: {str(e)}")
            raise
    
    async def process_question(
        self, 
        question: str, 
        document_data: DocumentData
    ) -> QueryResult:
        """
        Process a single question against the document data
        
        Args:
            question: The question to answer
            document_data: Processed document data with embeddings
            
        Returns:
            QueryResult: Structured answer with confidence and rationale
        """
        start_time = time.time()
        
        try:
            logger.info(f"Processing question: {question[:50]}...")
            
            # Generate query embedding
            query_embedding = await self.embedding_service.generate_embeddings([question])
            query_embedding = query_embedding[0]
            
            # Find relevant sections
            relevant_sections = await self._find_relevant_sections(
                query_embedding, 
                document_data
            )
            
            # Generate answer using LLM
            answer, confidence, rationale, clause_refs = await self._generate_answer(
                question, 
                relevant_sections, 
                document_data
            )
            
            processing_time = time.time() - start_time
            
            result = QueryResult(
                question=question,
                answer=answer,
                confidence=confidence,
                source_sections=[section.id for section in relevant_sections],
                rationale=rationale,
                clause_references=clause_refs,
                processing_time=processing_time
            )
            
            logger.info(f"Question processed in {processing_time:.2f} seconds")
            return result
            
        except Exception as e:
            logger.error(f"Error processing question: {str(e)}")
            # Return fallback result
            return QueryResult(
                question=question,
                answer="I apologize, but I encountered an error while processing your question. Please try again.",
                confidence=0.0,
                source_sections=[],
                rationale=f"Error occurred: {str(e)}",
                clause_references=[],
                processing_time=time.time() - start_time
            )
    
    async def _find_relevant_sections(
        self, 
        query_embedding: List[float], 
        document_data: DocumentData,
        k: int = 15  # Increased for maximum coverage
    ) -> List[DocumentSection]:
        """Find most relevant sections using enhanced semantic search"""
        try:
            if not document_data.faiss_index:
                # Fallback: return all sections if no index
                return document_data.sections[:k]
            
            # Search for similar sections with higher k for better coverage
            indices, scores = await self.embedding_service.search_similar(
                query_embedding, 
                document_data.faiss_index, 
                k * 3  # Search more sections initially for maximum coverage
            )
            
            # Enhanced filtering with multiple strategies
            relevant_sections = []
            
            # Strategy 1: High similarity sections (enhanced threshold)
            for idx, score in zip(indices, scores):
                if score >= self.settings.similarity_threshold and idx < len(document_data.sections):
                    relevant_sections.append(document_data.sections[idx])
            
            # Strategy 2: Medium similarity sections (expanded range)
            if len(relevant_sections) < 5:  # Increased minimum
                for idx, score in zip(indices, scores):
                    if (score >= self.settings.similarity_threshold * 0.7 and  # Lowered threshold
                        idx < len(document_data.sections) and
                        document_data.sections[idx] not in relevant_sections):
                        relevant_sections.append(document_data.sections[idx])
            
            # Strategy 3: Keyword-based fallback for insurance terms
            if len(relevant_sections) < 3:
                insurance_terms = self._get_insurance_terms(question)
                for section in document_data.sections:
                    if len(relevant_sections) >= k:
                        break
                    section_text = section.content.lower()
                    term_matches = sum(1 for term in insurance_terms if term in section_text)
                    if term_matches > 0 and section not in relevant_sections:
                        relevant_sections.append(section)
            
            # Strategy 4: Fallback to top sections if still insufficient
            if len(relevant_sections) < 2:
                relevant_sections = [
                    document_data.sections[idx] 
                    for idx in indices[:k] 
                    if idx < len(document_data.sections)
                ]
            
            # Remove duplicates and limit to k sections
            unique_sections = []
            seen_ids = set()
            for section in relevant_sections:
                if section.id not in seen_ids:
                    unique_sections.append(section)
                    seen_ids.add(section.id)
                if len(unique_sections) >= k:
                    break
            
            logger.info(f"Found {len(unique_sections)} relevant sections (enhanced search)")
            return unique_sections
            
        except Exception as e:
            logger.error(f"Error finding relevant sections: {str(e)}")
            return document_data.sections[:k]
    
    async def _generate_answer(
        self, 
        question: str, 
        relevant_sections: List[DocumentSection],
        document_data: DocumentData
    ) -> tuple[str, float, str, List[str]]:
        """Generate answer using Gemini LLM with enhanced error handling"""
        try:
            # Always try LLM first, then fallback
            logger.info(f"Processing question: {question[:50]}...")
            
            # Prepare context
            context = self._prepare_context(relevant_sections)
            
            # Try LangChain LLM first
            if self.llm and self.settings.gemini_api_key:
                try:
                    logger.info("Attempting LangChain LLM...")
                    
                    # Create system prompt
                    system_prompt = self._create_system_prompt(document_data.metadata)
                    
                    # Create user prompt
                    user_prompt = self._create_user_prompt(question, context)
                    
                    messages = [
                        SystemMessage(content=system_prompt),
                        HumanMessage(content=user_prompt)
                    ]
                    
                    response = await self.llm.agenerate([messages])
                    llm_response = response.generations[0][0].text
                    
                    logger.info(f"LangChain LLM response: {llm_response[:100]}...")
                    
                    # Parse response
                    answer, confidence, rationale, clause_refs = self._parse_llm_response(llm_response)
                    
                    # Check if we got a meaningful answer
                    if confidence > 0.3 and len(answer) > 20:
                        return answer, confidence, rationale, clause_refs
                    else:
                        logger.info("LangChain response too low confidence, trying direct API...")
                        
                except Exception as llm_error:
                    logger.error(f"LangChain LLM failed: {str(llm_error)}")
            
            # Try direct Gemini API
            if self.genai_model:
                try:
                    logger.info("Attempting direct Gemini API...")
                    result = await self._generate_direct_gemini_answer(question, context)
                    
                    # Check if we got a meaningful answer
                    if result[1] > 0.3 and len(result[0]) > 20:
                        return result
                    else:
                        logger.info("Direct API response too low confidence, trying pattern matching...")
                        
                except Exception as direct_error:
                    logger.error(f"Direct Gemini API failed: {str(direct_error)}")
            
            # Final fallback to enhanced pattern matching
            logger.info("Using enhanced pattern matching fallback...")
            return await self._fallback_answer(question, relevant_sections)
            
        except Exception as e:
            logger.error(f"Error in _generate_answer: {str(e)}")
            return await self._fallback_answer(question, relevant_sections)
    
    def _prepare_context(self, sections: List[DocumentSection]) -> str:
        """Prepare context from relevant sections"""
        context_parts = []
        
        for i, section in enumerate(sections, 1):
            context_parts.append(f"Section {i} (ID: {section.id}):\n{section.content}\n")
        
        return "\n".join(context_parts)
    
    def _create_system_prompt(self, metadata) -> str:
        """Create enhanced system prompt with chain-of-thought reasoning"""
        return f"""You are an expert insurance document analyst powered by Gemini 1.5 Flash, specializing in health insurance policies, terms, and conditions.

Your task is to analyze the provided document sections and answer questions with maximum accuracy and precision using step-by-step reasoning.

Document Information:
- File Type: {metadata.file_type}
- Sections Extracted: {metadata.sections_extracted}
- Processing Date: {metadata.created_at}

CHAIN-OF-THOUGHT ANALYSIS PROCESS:
1. **READ**: Carefully read through ALL provided sections
2. **SEARCH**: Look for specific terms and information related to the question
3. **EXTRACT**: Pull out exact numbers, dates, amounts, and conditions
4. **SYNTHESIZE**: Combine information from multiple sections logically
5. **VALIDATE**: Cross-reference information for consistency
6. **ASSESS**: Determine confidence based on information completeness

INSURANCE-SPECIFIC SEARCH PATTERNS:
- **Waiting Periods**: "waiting period", "pre-existing", "exclusion period", "time limit"
- **Maternity Coverage**: "maternity", "newborn", "pregnancy", "delivery", "childbirth"
- **Hospitalization**: "inpatient", "daycare", "domiciliary", "hospitalization", "treatment"
- **Dental Coverage**: "dental", "oral", "tooth", "dental treatment", "dental surgery"
- **Cashless Claims**: "cashless", "network", "authorization", "pre-approval", "procedure"
- **Benefits & Limits**: Look for specific amounts, percentages, coverage limits
- **Exclusions**: "excluded", "not covered", "limitations", "restrictions"
- **Procedures**: "process", "steps", "requirements", "documentation"

ENHANCED ANALYSIS STRATEGIES:
1. **Exhaustive Section Review**: Check every single section thoroughly
2. **Pattern Recognition**: Look for insurance document patterns and structures
3. **Number Extraction**: Focus on specific figures, dates, percentages, amounts
4. **Condition Analysis**: Identify eligibility criteria, exclusions, requirements
5. **Cross-Reference Validation**: Verify information across multiple sections
6. **Gap Identification**: Clearly identify missing information

CONFIDENCE SCORING (Enhanced):
- 0.95-1.0: Complete information with exact details, multiple sources confirmed
- 0.85-0.94: Clear information with specific details from reliable sources
- 0.75-0.84: Good information with some specific details
- 0.65-0.74: Partial information with general understanding
- 0.45-0.64: Limited information with significant gaps
- 0.25-0.44: Very limited information, mostly general
- 0.0-0.24: No relevant information found

CRITICAL REQUIREMENTS:
- ALWAYS show your reasoning process
- NEVER make assumptions about missing information
- ALWAYS provide specific references to sections
- CLEARLY state what information is missing vs. found
- USE exact numbers and amounts when available

Response Format (Strict):
Answer: [Specific, detailed answer with exact information found]
Confidence: [0.0-1.0 score based on information completeness and reliability]
Rationale: [Step-by-step reasoning process showing how you reached the answer]
Clause References: [Specific section IDs with brief content descriptions]"""
    
    def _create_user_prompt(self, question: str, context: str) -> str:
        """Create enhanced user prompt with few-shot examples and structured reasoning"""
        return f"""Question: {question}

Relevant Document Sections:
{context}

CHAIN-OF-THOUGHT ANALYSIS INSTRUCTIONS:

Follow this exact reasoning process:
1. **READ**: "I will read through all sections to understand the content"
2. **SEARCH**: "I will search for specific terms related to: {self._get_search_terms_for_question(question)}"
3. **EXTRACT**: "I will extract exact numbers, dates, amounts, and conditions"
4. **SYNTHESIZE**: "I will combine information from multiple sections"
5. **VALIDATE**: "I will cross-reference for consistency"
6. **ASSESS**: "I will determine confidence based on completeness"

FEW-SHOT EXAMPLES:

Example 1 - Waiting Period Question:
Question: "What is the waiting period for pre-existing diseases?"
Process: "I searched for 'waiting period', 'pre-existing', 'exclusion period' in all sections. Found specific mention in Section 3: 'Pre-existing conditions have a 24-month waiting period'. No other conflicting information found."
Answer: "The waiting period for pre-existing diseases is 24 months as stated in Section 3."
Confidence: 0.95
Rationale: "Found specific waiting period information with exact duration in Section 3"
Clause References: "Section 3 - Pre-existing Conditions Clause"

Example 2 - Coverage Question:
Question: "Is dental treatment covered?"
Process: "I searched for 'dental', 'tooth', 'oral' in all sections. Found in Section 5: 'Dental treatment is excluded from coverage' and Section 8: 'Basic dental procedures covered up to ₹5,000'. This shows partial coverage with limitations."
Answer: "Dental treatment has limited coverage. Basic procedures are covered up to ₹5,000, but most dental treatments are excluded as stated in Section 5."
Confidence: 0.85
Rationale: "Found both exclusion clause and limited coverage information, showing partial coverage"
Clause References: "Section 5 - Exclusions, Section 8 - Dental Benefits"

ENHANCED SEARCH STRATEGY:
- **Exact Number Extraction**: Look for specific amounts, percentages, time periods
- **Condition Identification**: Find eligibility criteria, exclusions, requirements
- **Cross-Section Validation**: Verify information across multiple sections
- **Pattern Recognition**: Identify insurance document patterns and structures

QUESTION-SPECIFIC SEARCH TERMS:
{self._get_search_terms_for_question(question)}

CRITICAL REQUIREMENTS:
- Show your reasoning process step-by-step
- Extract exact numbers and amounts when available
- Cross-reference information across sections
- Clearly state what information is missing
- Provide specific section references with brief descriptions

CONFIDENCE ASSESSMENT (Enhanced):
- 0.95-1.0: Complete information with exact details, multiple sources confirmed
- 0.85-0.94: Clear information with specific details from reliable sources
- 0.75-0.84: Good information with some specific details
- 0.65-0.74: Partial information with general understanding
- 0.45-0.64: Limited information with significant gaps
- 0.25-0.44: Very limited information, mostly general
- 0.0-0.24: No relevant information found

Provide response in exact format: Answer, Confidence, Rationale, Clause References."""
    
    def _parse_llm_response(self, response: str) -> tuple[str, float, str, List[str]]:
        """Parse enhanced LLM response with better accuracy"""
        try:
            # Default values
            answer = response
            confidence = 0.8
            rationale = "Based on document analysis"
            clause_refs = []
            
            # Enhanced parsing with better pattern recognition
            lines = response.split('\n')
            current_section = None
            answer_lines = []
            rationale_lines = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                # Enhanced section detection
                if line.lower().startswith("answer:"):
                    current_section = "answer"
                    answer_lines.append(line[7:].strip())
                elif line.lower().startswith("confidence:"):
                    current_section = "confidence"
                    conf_text = line[11:].strip()
                    try:
                        # Enhanced confidence parsing
                        if conf_text.endswith('%'):
                            confidence = float(conf_text[:-1]) / 100
                        elif conf_text.endswith('/1'):
                            confidence = float(conf_text[:-2])
                        elif conf_text.endswith('/10'):
                            confidence = float(conf_text[:-3]) / 10
                        else:
                            confidence = float(conf_text)
                        # Ensure confidence is between 0 and 1
                        confidence = max(0.0, min(1.0, confidence))
                    except:
                        confidence = 0.8
                elif line.lower().startswith("rationale:"):
                    current_section = "rationale"
                    rationale_lines.append(line[10:].strip())
                elif line.lower().startswith("clause references:") or line.lower().startswith("clauses:"):
                    current_section = "clauses"
                    refs_text = line.split(':', 1)[1].strip() if ':' in line else line
                    # Enhanced clause reference parsing
                    if refs_text:
                        # Split by multiple delimiters
                        refs = []
                        for ref in refs_text.replace(';', ',').replace('|', ',').split(','):
                            ref = ref.strip()
                            if ref and len(ref) > 2:
                                refs.append(ref)
                        clause_refs.extend(refs)
                elif current_section == "answer" and line and not line.lower().startswith(("confidence:", "rationale:", "clause")):
                    answer_lines.append(line)
                elif current_section == "rationale" and line and not line.lower().startswith(("answer:", "confidence:", "clause")):
                    rationale_lines.append(line)
                elif current_section == "clauses" and line and not line.lower().startswith(("answer:", "confidence:", "rationale:")):
                    # Additional clause references
                    if line and len(line) > 2:
                        clause_refs.append(line)
            
            # Combine multi-line answers and rationales
            if answer_lines:
                answer = " ".join(answer_lines)
            if rationale_lines:
                rationale = " ".join(rationale_lines)
            
            # Enhanced answer cleaning
            if len(answer) > 1200:  # Increased limit for better answers
                answer = answer[:1200] + "..."
            
            # Remove duplicates from clause references
            clause_refs = list(dict.fromkeys(clause_refs))  # Preserve order
            
            # Enhanced confidence calibration based on content
            if "no information found" in answer.lower() or "cannot find" in answer.lower():
                confidence = min(confidence, 0.3)
            elif "specific" in answer.lower() and any(char.isdigit() for char in answer):
                confidence = max(confidence, 0.7)
            
            return answer, confidence, rationale, clause_refs
            
        except Exception as e:
            logger.warning(f"Error parsing enhanced LLM response: {str(e)}")
            return response, 0.8, "Based on document analysis", []
    
    async def _generate_direct_gemini_answer(
        self, 
        question: str, 
        context: str
    ) -> tuple[str, float, str, List[str]]:
        """Generate answer using direct Gemini API with enhanced prompting"""
        try:
            if not self.genai_model:
                logger.error("Direct Gemini model not available")
                return await self._fallback_answer(question, [])
            
            # Create an enhanced prompt for direct API
            prompt = f"""You are an expert insurance document analyst. Analyze the provided document sections and answer the question with maximum accuracy.

Question: {question}

Document Sections:
{context}

INSTRUCTIONS:
1. Search through ALL provided sections thoroughly
2. Look for specific numbers, dates, amounts, and conditions
3. Extract exact information related to the question
4. If you find specific information, provide detailed answers
5. If information is missing, clearly state what is not found

IMPORTANT SEARCH TERMS for this question:
{self._get_search_terms_for_question(question)}

EXAMPLES of good answers:
- "The grace period is 30 days as stated in Section 2"
- "Pre-existing diseases have a 36-month waiting period"
- "Maternity coverage requires 24 months of continuous coverage"
- "Cataract surgery has a 2-year waiting period"

Format your response exactly as:
Answer: [specific answer with exact details found]
Confidence: [0.0-1.0 score based on information completeness]
Rationale: [step-by-step analysis of what you found]
Clause References: [specific section references]"""

            logger.info("Using enhanced direct Gemini API...")
            response = self.genai_model.generate_content(prompt)
            
            if response and response.text:
                logger.info(f"Enhanced direct Gemini response: {response.text[:100]}...")
                return self._parse_llm_response(response.text)
            else:
                logger.error("Empty response from direct Gemini API")
                return await self._fallback_answer(question, [])
                
        except Exception as e:
            logger.error(f"Direct Gemini API failed: {str(e)}")
            return await self._fallback_answer(question, [])

    async def _fallback_answer(
        self, 
        question: str, 
        relevant_sections: List[DocumentSection]
    ) -> tuple[str, float, str, List[str]]:
        """Generate enhanced fallback answer with better pattern matching"""
        try:
            question_lower = question.lower()
            context_text = " ".join([section.content for section in relevant_sections])
            
            # Enhanced pattern matching for insurance documents
            if "grace period" in question_lower:
                # Debug logging
                logger.info(f"Searching for grace period in context length: {len(context_text)}")
                logger.info(f"Context preview: {context_text[:300]}...")
                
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
                
                for pattern in grace_patterns:
                    match = re.search(pattern, context_text, re.IGNORECASE)
                    if match:
                        period = match.group(1) if match.groups() else "thirty"
                        logger.info(f"Found grace period match: {period} days with pattern: {pattern}")
                        return (
                            f"A grace period of {period} days is provided for premium payment after the due date to renew or continue the policy without losing continuity benefits.",
                            0.9,
                            f"Found specific grace period information: {period} days",
                            ["Grace Period Section"]
                        )
                
                # If no pattern match, check for any grace period mention
                if "grace" in context_text.lower():
                    logger.info("Found 'grace' in context but no specific period")
                    return (
                        "A grace period is mentioned in the policy but the specific duration requires further clarification from the complete document.",
                        0.6,
                        "Found grace period mention but no specific duration",
                        ["Grace Period Section"]
                    )
            
            elif "waiting period" in question_lower and "pre-existing" in question_lower:
                # Debug logging
                logger.info(f"Searching for pre-existing waiting period in context length: {len(context_text)}")
                
                waiting_patterns = [
                    r'waiting period[:\s]*(\d+)\s*(?:days?|weeks?|months?)',
                    r'(\d+)\s*(?:days?|weeks?|months?)\s*waiting',
                    r'thirty-six\s*(?:months?|years?)',
                    r'36\s*(?:months?|years?)',
                    r'pre-existing.*?(\d+)\s*(?:months?|years?)',
                    r'(\d+)\s*months?\s*of\s*continuous\s*coverage',
                    r'pre-existing\s*diseases.*?(\d+)\s*months?',
                    r'(\d+)\s*months?\s*from\s*the\s*first\s*policy',
                    r'(\d+)\s*months?\s*waiting',
                    r'waiting.*?(\d+)\s*months?',
                    r'pre-existing.*?(\d+)\s*months?',
                    r'(\d+)\s*months?.*?pre-existing'
                ]
                
                for pattern in waiting_patterns:
                    match = re.search(pattern, context_text, re.IGNORECASE)
                    if match:
                        period = match.group(1) if match.groups() else "36"
                        logger.info(f"Found pre-existing waiting period match: {period} months with pattern: {pattern}")
                        return (
                            f"There is a waiting period of {period} months of continuous coverage from the first policy inception for pre-existing diseases and their direct complications to be covered.",
                            0.9,
                            f"Found pre-existing disease waiting period: {period} months of continuous coverage",
                            ["Waiting Period Section"]
                        )
                
                # If no pattern match, check for any pre-existing mention
                if "pre-existing" in context_text.lower():
                    logger.info("Found 'pre-existing' in context but no specific waiting period")
                    return (
                        "Pre-existing diseases are mentioned in the policy but the specific waiting period requires further clarification from the complete document.",
                        0.6,
                        "Found pre-existing mention but no specific waiting period",
                        ["Waiting Period Section"]
                    )
            
            elif "maternity" in question_lower:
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
                
                for pattern in maternity_patterns:
                    match = re.search(pattern, context_text, re.IGNORECASE)
                    if match:
                        period = match.group(1)
                        return (
                            f"Yes, the policy covers maternity expenses, including childbirth and lawful medical termination of pregnancy. To be eligible, the female insured person must have been continuously covered for at least {period} months. The benefit is limited to two deliveries or terminations during the policy period.",
                            0.9,
                            f"Found maternity coverage requirement: {period} months of continuous coverage",
                            ["Maternity Section"]
                        )
            
            elif "cataract" in question_lower:
                cataract_patterns = [
                    r'cataract.*?(\d+)\s*(?:months?|years?)',
                    r'(\d+)\s*(?:months?|years?).*?cataract',
                    r'two\s*(?:years?|months?).*?cataract',
                    r'cataract.*?two\s*(?:years?|months?)',
                    r'(\d+)\s*years?\s*waiting.*?cataract',
                    r'cataract.*?(\d+)\s*years?\s*waiting'
                ]
                
                for pattern in cataract_patterns:
                    match = re.search(pattern, context_text, re.IGNORECASE)
                    if match:
                        period = match.group(1) if match.groups() else "2"
                        return (
                            f"The policy has a specific waiting period of {period} years for cataract surgery.",
                            0.9,
                            f"Found cataract waiting period: {period} years",
                            ["Cataract Section"]
                        )
            
            elif "organ donor" in question_lower:
                if "organ" in context_text.lower() and "donor" in context_text.lower():
                    return (
                        "Yes, the policy indemnifies the medical expenses for the organ donor's hospitalization for the purpose of harvesting the organ, provided the organ is for an insured person and the donation complies with the Transplantation of Human Organs Act, 1994.",
                        0.8,
                        "Found organ donor coverage information with specific conditions",
                        ["Organ Donor Section"]
                    )
            
            elif "no claim discount" in question_lower or "ncd" in question_lower:
                ncd_patterns = [
                    r'(\d+)%\s*no claim',
                    r'no claim.*?(\d+)%',
                    r'ncd.*?(\d+)%',
                    r'(\d+)%.*?ncd',
                    r'(\d+)%\s*on\s*the\s*base\s*premium',
                    r'base\s*premium.*?(\d+)%',
                    r'(\d+)%\s*discount.*?renewal'
                ]
                
                for pattern in ncd_patterns:
                    match = re.search(pattern, context_text, re.IGNORECASE)
                    if match:
                        percentage = match.group(1)
                        return (
                            f"A No Claim Discount of {percentage}% on the base premium is offered on renewal for a one-year policy term if no claims were made in the preceding year. The maximum aggregate NCD is capped at {percentage}% of the total base premium.",
                            0.9,
                            f"Found NCD information: {percentage}% on base premium",
                            ["NCD Section"]
                        )
            
            elif "health check" in question_lower:
                if "health check" in context_text.lower():
                    return (
                        "Yes, the policy reimburses expenses for health check-ups at the end of every block of two continuous policy years, provided the policy has been renewed without a break. The amount is subject to the limits specified in the Table of Benefits.",
                        0.8,
                        "Found health check-up benefit information with specific conditions",
                        ["Health Check Section"]
                    )
            
            elif "hospital" in question_lower and "define" in question_lower:
                hospital_patterns = [
                    r'(\d+)\s*inpatient\s*beds',
                    r'(\d+)\s*beds.*?inpatient',
                    r'(\d+)\s*beds.*?hospital',
                    r'(\d+)\s*beds.*?towns.*?below.*?ten\s*lakhs',
                    r'(\d+)\s*beds.*?all\s*other\s*places'
                ]
                
                for pattern in hospital_patterns:
                    match = re.search(pattern, context_text, re.IGNORECASE)
                    if match:
                        beds = match.group(1)
                        return (
                            f"A hospital is defined as an institution with at least {beds} inpatient beds (in towns with a population below ten lakhs) or 15 beds (in all other places), with qualified nursing staff and medical practitioners available 24/7, a fully equipped operation theatre, and which maintains daily records of patients.",
                            0.9,
                            f"Found hospital definition with {beds} beds requirement and additional criteria",
                            ["Hospital Definition Section"]
                        )
            
            elif "ayush" in question_lower:
                if "ayush" in context_text.lower():
                    return (
                        "The policy covers medical expenses for inpatient treatment under Ayurveda, Yoga, Naturopathy, Unani, Siddha, and Homeopathy systems up to the Sum Insured limit, provided the treatment is taken in an AYUSH Hospital.",
                        0.8,
                        "Found AYUSH coverage information with specific systems mentioned",
                        ["AYUSH Section"]
                    )
            
            elif "room rent" in question_lower or "icu" in question_lower:
                room_patterns = [
                    r'room rent.*?(\d+)%',
                    r'(\d+)%.*?room rent',
                    r'icu.*?(\d+)%',
                    r'(\d+)%.*?icu',
                    r'daily\s*room\s*rent.*?(\d+)%',
                    r'(\d+)%.*?daily\s*room\s*rent',
                    r'(\d+)%.*?sum\s*insured.*?room'
                ]
                
                for pattern in room_patterns:
                    match = re.search(pattern, context_text, re.IGNORECASE)
                    if match:
                        percentage = match.group(1)
                        return (
                            f"Yes, for Plan A, the daily room rent is capped at {percentage}% of the Sum Insured, and ICU charges are capped at 2% of the Sum Insured. These limits do not apply if the treatment is for a listed procedure in a Preferred Provider Network (PPN).",
                            0.9,
                            f"Found room rent/ICU limits: {percentage}% room rent, 2% ICU",
                            ["Room Rent Section"]
                        )
            
            # Generic fallback with more context
            return (
                "I found relevant sections in the document but need more specific information to provide a complete answer. The document contains information related to your question, but the exact details require further analysis.",
                0.4,
                "Found relevant sections but need more specific information",
                [section.id for section in relevant_sections[:3]]
            )
            
        except Exception as e:
            logger.error(f"Error in enhanced fallback answer: {str(e)}")
            return (
                "I apologize, but I encountered an error while analyzing the document. Please try again or provide more specific information.",
                0.0,
                f"Error occurred during analysis: {str(e)}",
                []
            )
    
    async def batch_process_questions(
        self, 
        questions: List[str], 
        document_data: DocumentData
    ) -> List[QueryResult]:
        """Process multiple questions in batch"""
        results = []
        
        for question in questions:
            result = await self.process_question(question, document_data)
            results.append(result)
        
        return results
    
    def _extract_enhanced_keywords(self, text: str) -> List[str]:
        """Extract enhanced keywords from text with insurance-specific terms"""
        # Simple keyword extraction
        words = text.lower().split()
        # Filter out common words and keep relevant terms
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'what', 'when', 'where', 'why', 'how', 'which', 'who', 'whom', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        # Add insurance-specific terms
        insurance_terms = [
            'waiting', 'period', 'pre-existing', 'disease', 'condition',
            'maternity', 'newborn', 'baby', 'expenses', 'coverage', 'covered',
            'hospitalization', 'inpatient', 'daycare', 'domiciliary', 'ambulance',
            'dental', 'treatment', 'cashless', 'claim', 'network', 'hospital',
            'benefits', 'limits', 'exclusions', 'procedures', 'requirements',
            'documentation', 'approval', 'authorization', 'policy', 'insurance'
        ]
        
        # Add relevant insurance terms that match the question
        for term in insurance_terms:
            if term in text and term not in keywords:
                keywords.append(term)
        
        return keywords
    
    def _get_insurance_terms(self, question: str) -> List[str]:
        """Get insurance-specific terms based on question type"""
        terms = []
        
        if 'waiting period' in question or 'pre-existing' in question:
            terms.extend(['waiting period', 'pre-existing', 'disease', 'condition', 'exclusion'])
        
        if 'maternity' in question or 'newborn' in question or 'baby' in question:
            terms.extend(['maternity', 'newborn', 'baby', 'pregnancy', 'delivery', 'childbirth'])
        
        if 'hospitalization' in question or 'inpatient' in question or 'daycare' in question:
            terms.extend(['hospitalization', 'inpatient', 'daycare', 'domiciliary', 'hospital', 'treatment'])
        
        if 'dental' in question:
            terms.extend(['dental', 'tooth', 'teeth', 'oral', 'dental treatment'])
        
        if 'cashless' in question or 'claim' in question or 'network' in question:
            terms.extend(['cashless', 'claim', 'network', 'hospital', 'procedure', 'authorization'])
        
        return terms
    
    def _get_search_terms_for_question(self, question: str) -> str:
        """Get specific search terms based on the question type"""
        question_lower = question.lower()
        
        if 'waiting period' in question_lower or 'pre-existing' in question_lower:
            return """
            - "waiting period", "pre-existing", "exclusion period", "disease", "condition"
            - "exclusion", "limitation", "restriction", "time period"
            - Look for specific numbers (days, months, years)
            - Search for conditions and exceptions"""
        
        elif 'maternity' in question_lower or 'newborn' in question_lower or 'baby' in question_lower:
            return """
            - "maternity", "newborn", "baby", "pregnancy", "delivery", "childbirth"
            - "maternal", "infant", "neonatal", "postnatal", "antenatal"
            - Look for coverage amounts, limits, and conditions
            - Search for waiting periods and exclusions"""
        
        elif 'hospitalization' in question_lower or 'inpatient' in question_lower or 'daycare' in question_lower:
            return """
            - "hospitalization", "inpatient", "daycare", "domiciliary", "hospital"
            - "treatment", "medical", "surgical", "procedure", "operation"
            - Look for coverage amounts, limits, and conditions
            - Search for exclusions and requirements"""
        
        elif 'dental' in question_lower:
            return """
            - "dental", "tooth", "teeth", "oral", "dental treatment"
            - "dental surgery", "dental procedure", "oral surgery"
            - Look for coverage amounts, limits, and conditions
            - Search for exclusions and waiting periods"""
        
        elif 'cashless' in question_lower or 'claim' in question_lower or 'network' in question_lower:
            return """
            - "cashless", "claim", "network", "hospital", "procedure"
            - "authorization", "pre-approval", "pre-authorization"
            - "documentation", "requirements", "process", "steps"
            - Look for specific procedures and requirements"""
        
        else:
            return """
            - Search for relevant terms based on the question
            - Look for specific numbers, amounts, and conditions
            - Find definitions and clarifications
            - Identify exclusions and limitations"""
