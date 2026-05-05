"""
Quality Assurance Agent - Validates and corrects OCR output
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.agent_base import AgentBase
from typing import Dict, Any
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


class QAAgent(AgentBase):
    """
    Quality assurance agent for OCR validation
    - Validates OCR output quality
    - Detects errors and inconsistencies
    - Applies LLM-based corrections
    - Ensures no hallucination
    """
    
    def __init__(self, message_bus, state_manager, config):
        super().__init__("qa", "QualityAssurance", config)
        self.message_bus = message_bus
        self.state_manager = state_manager
        self.enable_validation = config.get("enable_validation", True)
        self.min_text_length = config.get("min_text_length", 20)
        self.check_hallucination = config.get("check_hallucination", True)
        
        self.message_bus.register_agent(self.agent_id, self)
        
        # Initialize LLM client
        api_key = os.getenv("GROQ_API_KEY")
        self.llm_client = Groq(api_key=api_key) if api_key else None
    
    def process(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Main QA processing"""
        if not self.validate_input(task):
            return {"success": False, "error": "Invalid input"}
        
        self.update_state("validating")
        
        # Get OCR result
        ocr_result = self.state_manager.get("ocr_result")
        if not ocr_result:
            return {"success": False, "error": "No OCR result"}
        
        extracted_text = ocr_result.get("text", "")
        
        print(f"  ✅ QA Agent: Validating OCR output...")
        
        try:
            # Step 1: Validate text quality
            validation_result = self._validate_text_quality(extracted_text)
            print(f"     Validation: {validation_result.get('status')}")
            
            if not validation_result.get("passed"):
                self.state_manager.add_warning(
                    f"Text quality issues: {validation_result.get('issues')}",
                    self.agent_id
                )
            
            # Step 2: Correct errors using LLM
            corrected_text = extracted_text
            if self.llm_client and len(extracted_text) > self.min_text_length:
                corrected_text = self._correct_with_llm(extracted_text)
                print(f"     Corrections Applied: Yes")
            else:
                print(f"     Corrections Applied: No (LLM unavailable)")
            
            # Step 3: Structure content
            structured_text = corrected_text
            if self.llm_client:
                structured_text = self._structure_content(corrected_text)
                print(f"     Structured: Yes")
            
            # Step 4: Check for hallucination
            if self.check_hallucination:
                hallucination_check = self._check_hallucination(
                    extracted_text,
                    corrected_text
                )
                if not hallucination_check.get("passed"):
                    self.state_manager.add_warning(
                        "Potential hallucination detected",
                        self.agent_id
                    )
                    # Revert to original if hallucination detected
                    structured_text = extracted_text
            
            # Store result
            qa_result = {
                "original_text": extracted_text,
                "corrected_text": corrected_text,
                "structured_text": structured_text,
                "validation": validation_result,
                "text_length": len(structured_text)
            }
            
            self.state_manager.set("qa_result", qa_result, self.agent_id)
            
            self.metrics["tasks_completed"] += 1
            self.update_state("completed")
            
            return {"success": True, "result": qa_result}
            
        except Exception as e:
            self.state_manager.add_error(str(e), self.agent_id)
            self.metrics["tasks_failed"] += 1
            return {"success": False, "error": str(e)}
    
    def _validate_text_quality(self, text: str) -> Dict:
        """Validate text quality"""
        issues = []
        
        # Check length
        if len(text) < self.min_text_length:
            issues.append("text_too_short")
        
        # Check for excessive special characters (OCR errors)
        special_char_ratio = sum(1 for c in text if not c.isalnum() and not c.isspace()) / max(len(text), 1)
        if special_char_ratio > 0.3:
            issues.append("excessive_special_chars")
        
        # Check for repeated characters (OCR artifacts)
        import re
        repeated_chars = re.findall(r'(.)\1{5,}', text)
        if repeated_chars:
            issues.append("repeated_characters")
        
        # Check word-to-space ratio
        words = text.split()
        if len(words) < 5:
            issues.append("too_few_words")
        
        passed = len(issues) == 0
        status = "passed" if passed else "failed"
        
        return {
            "passed": passed,
            "status": status,
            "issues": issues,
            "text_length": len(text),
            "word_count": len(words)
        }
    
    def _correct_with_llm(self, text: str) -> str:
        """Correct OCR errors using LLM"""
        if not self.llm_client:
            return text
        
        prompt = f"""You are correcting OCR output from handwritten notes.

OCR Output:
{text}

Instructions:
1. Fix spelling errors
2. Preserve ALL chemical formulas and equations
3. Fix obvious OCR mistakes
4. Keep technical terms accurate
5. Return ONLY the corrected text - NO explanations
6. Do NOT add content that wasn't in the original
7. If text mentions diagrams, keep those references

Corrected text:"""
        
        try:
            completion = self.llm_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You correct OCR errors. Return ONLY corrected text. Never add content."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=4000
            )
            
            corrected = completion.choices[0].message.content.strip()
            
            # Validate correction
            if "please provide" in corrected.lower() or len(corrected) < len(text) * 0.5:
                return text
            
            return corrected
            
        except Exception as e:
            print(f"     LLM correction error: {e}")
            return text
    
    def _structure_content(self, text: str) -> str:
        """Structure content using LLM"""
        if not self.llm_client or len(text) < 50:
            return text
        
        prompt = f"""Structure these notes properly.

Original Notes:
{text}

Instructions:
1. Add markdown headings where appropriate
2. Keep all content from original
3. Organize into logical sections
4. Use bullet points for lists
5. Preserve equations and formulas
6. Keep [DIAGRAM] markers
7. Do NOT add explanations or extra content

Return structured markdown:"""
        
        try:
            completion = self.llm_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You structure notes into markdown. Keep all original content."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=4000
            )
            
            structured = completion.choices[0].message.content.strip()
            
            if "please provide" in structured.lower():
                return text
            
            return structured
            
        except Exception as e:
            print(f"     Structuring error: {e}")
            return text
    
    def _check_hallucination(self, original: str, corrected: str) -> Dict:
        """Check if LLM added content (hallucination)"""
        # Simple heuristic: corrected shouldn't be much longer
        length_ratio = len(corrected) / max(len(original), 1)
        
        # Check for common hallucination phrases
        hallucination_phrases = [
            "i'd be happy to",
            "here is the",
            "let me help",
            "i can assist",
            "please note"
        ]
        
        has_hallucination_phrase = any(
            phrase in corrected.lower() 
            for phrase in hallucination_phrases
        )
        
        passed = length_ratio < 1.5 and not has_hallucination_phrase
        
        return {
            "passed": passed,
            "length_ratio": length_ratio,
            "has_hallucination_phrase": has_hallucination_phrase
        }
    
    def validate_input(self, task: Dict[str, Any]) -> bool:
        """Validate input"""
        ocr_result = self.state_manager.get("ocr_result")
        
        if not ocr_result:
            self.state_manager.add_error("No OCR result available", self.agent_id)
            return False
        
        if not ocr_result.get("text"):
            self.state_manager.add_error("OCR result has no text", self.agent_id)
            return False
        
        return True
