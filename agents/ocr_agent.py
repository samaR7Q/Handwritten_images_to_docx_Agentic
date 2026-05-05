"""
OCR Agent - Autonomous OCR engine selection and execution
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.agent_base import AgentBase
from typing import Dict, Any, List
from dotenv import load_dotenv
import numpy as np

load_dotenv()


class OCRAgent(AgentBase):
    """
    Autonomous OCR agent with intelligent engine selection
    - Analyzes image characteristics
    - Selects optimal OCR engine
    - Manages fallback strategies
    - Self-evaluates confidence
    """
    
    def __init__(self, message_bus, state_manager, config):
        super().__init__("ocr", "OCR", config)
        self.message_bus = message_bus
        self.state_manager = state_manager
        self.prefer_local = config.get("prefer_local", False)
        self.confidence_threshold = config.get("confidence_threshold", 0.5)
        self.engines = config.get("engines", ["api", "florence", "got", "easyocr"])
        
        self.message_bus.register_agent(self.agent_id, self)
        
        # Lazy load OCR engines
        self.api_ocr = None
        self.florence_ocr = None
        self.got_ocr = None
        self.easy_reader = None
    
    def process(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Main OCR processing with autonomous engine selection"""
        if not self.validate_input(task):
            return {"success": False, "error": "Invalid input"}
        
        self.update_state("processing")
        
        # Get image path from preprocessing result
        preprocessing_result = self.state_manager.get("preprocessing_result")
        if not preprocessing_result:
            return {"success": False, "error": "No preprocessing result"}
        
        original_path = preprocessing_result.get("original_path")
        preprocessed_path = preprocessing_result.get("preprocessed_path")
        
        print(f"  🔍 OCR Agent: Analyzing image characteristics...")
        
        try:
            # Step 1: Analyze image to determine best OCR strategy
            image_characteristics = self._analyze_image_characteristics(original_path)
            
            # Step 2: Select OCR engine based on characteristics
            selected_engine = self._select_ocr_engine(image_characteristics)
            print(f"     Selected Engine: {selected_engine}")
            
            self.state_manager.add_decision(
                decision=f"ocr_engine: {selected_engine}",
                agent_id=self.agent_id,
                rationale=f"Image type: {image_characteristics.get('type')}"
            )
            
            # Step 3: Execute OCR with fallback
            ocr_result = self._execute_ocr_with_fallback(
                original_path,
                preprocessed_path,
                selected_engine
            )
            
            # Step 4: Self-evaluate confidence
            confidence_assessment = self._assess_confidence(ocr_result)
            ocr_result["confidence_assessment"] = confidence_assessment
            
            print(f"     Method: {ocr_result.get('method')}")
            print(f"     Confidence: {ocr_result.get('confidence', 0):.2%}")
            print(f"     Text Length: {len(ocr_result.get('text', ''))} chars")
            
            # Store result
            self.state_manager.set("ocr_result", ocr_result, self.agent_id)
            
            self.metrics["tasks_completed"] += 1
            self.update_state("completed")
            
            return {"success": True, "result": ocr_result}
            
        except Exception as e:
            self.state_manager.add_error(str(e), self.agent_id)
            self.metrics["tasks_failed"] += 1
            return {"success": False, "error": str(e)}
    
    def _analyze_image_characteristics(self, image_path: str) -> Dict:
        """Analyze image to determine optimal OCR approach"""
        import cv2
        
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            return {"type": "unknown"}
        
        # Check for handwriting indicators
        edges = cv2.Canny(img, 50, 150)
        edge_density = np.count_nonzero(edges) / edges.size
        
        # Check for formulas (high symbol density)
        _, binary = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        small_components = sum(1 for c in contours if cv2.contourArea(c) < 100)
        
        characteristics = {
            "edge_density": edge_density,
            "small_components": small_components,
            "type": "unknown"
        }
        
        # Classify image type
        if edge_density > 0.15:
            characteristics["type"] = "handwritten"
        elif small_components > 50:
            characteristics["type"] = "formula_heavy"
        else:
            characteristics["type"] = "printed"
        
        return characteristics
    
    def _select_ocr_engine(self, characteristics: Dict) -> str:
        """Autonomous engine selection based on image characteristics"""
        image_type = characteristics.get("type", "unknown")
        
        # Decision matrix
        engine_scores = []
        
        for engine in self.engines:
            score = 0
            
            if engine == "api":
                # API is good for all types but requires key
                if os.getenv("GROQ_API_KEY") and not self.prefer_local:
                    score = 90
            
            elif engine == "florence":
                # Florence is good for mixed content
                if image_type in ["printed", "formula_heavy"]:
                    score = 80
                else:
                    score = 70
            
            elif engine == "got":
                # GOT-OCR excels at handwriting and formulas
                if image_type in ["handwritten", "formula_heavy"]:
                    score = 85
                else:
                    score = 60
            
            elif engine == "easyocr":
                # EasyOCR is reliable fallback
                score = 50
            
            engine_scores.append({"name": engine, "score": score})
        
        # Select best engine
        criteria = {"score": 1.0}
        best_engine = self.make_decision(engine_scores, criteria)
        
        return best_engine.get("name", "easyocr")
    
    def _execute_ocr_with_fallback(self, original_path: str, 
                                   preprocessed_path: str, 
                                   primary_engine: str) -> Dict:
        """Execute OCR with intelligent fallback"""
        # Try primary engine
        result = self._execute_single_engine(original_path, primary_engine)
        
        if self._is_good_result(result):
            return result
        
        # Try with preprocessed image
        print(f"     Retrying with preprocessed image...")
        result = self._execute_single_engine(preprocessed_path, primary_engine)
        
        if self._is_good_result(result):
            return result
        
        # Fallback to other engines
        print(f"     Falling back to alternative engines...")
        for engine in self.engines:
            if engine != primary_engine:
                result = self._execute_single_engine(original_path, engine)
                if self._is_good_result(result):
                    return result
        
        # All failed
        return {
            "text": "",
            "confidence": 0,
            "method": "all_failed",
            "error": "All OCR engines failed"
        }
    
    def _execute_single_engine(self, image_path: str, engine: str) -> Dict:
        """Execute single OCR engine"""
        try:
            print(f"     Trying {engine}...")
            if engine == "api":
                return self._run_api_ocr(image_path)
            elif engine == "florence":
                return self._run_florence_ocr(image_path)
            elif engine == "got":
                return self._run_got_ocr(image_path)
            elif engine == "easyocr":
                return self._run_easyocr(image_path)
            else:
                return {"text": "", "confidence": 0, "error": "Unknown engine"}
        except Exception as e:
            print(f"     ❌ {engine} failed: {str(e)[:100]}")
            return {"text": "", "confidence": 0, "error": str(e)}
    
    def _run_api_ocr(self, image_path: str) -> Dict:
        """Run Groq Llama Vision API"""
        if not self.api_ocr:
            try:
                # Import from local tools folder
                tools_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'tools')
                if tools_path not in sys.path:
                    sys.path.insert(0, tools_path)
                
                from vision_ocr import VisionOCR
                self.api_ocr = VisionOCR()
            except Exception as e:
                print(f"     ❌ Failed to load Vision OCR: {e}")
                return {"text": "", "confidence": 0, "error": f"Vision OCR not available: {e}"}
        
        return self.api_ocr.extract_text_from_image(image_path)
    
    def _run_florence_ocr(self, image_path: str) -> Dict:
        """Run Florence-2 local OCR"""
        if not self.florence_ocr:
            try:
                tools_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'tools')
                if tools_path not in sys.path:
                    sys.path.insert(0, tools_path)
                
                from florence_local_ocr import FlorenceLocalOCR
                self.florence_ocr = FlorenceLocalOCR()
            except Exception as e:
                print(f"     ❌ Failed to load Florence: {e}")
                return {"text": "", "confidence": 0, "error": f"Florence not available: {e}"}
        
        if self.florence_ocr.available:
            return self.florence_ocr.extract_text_from_image(image_path)
        return {"text": "", "confidence": 0, "error": "Florence not available"}
    
    def _run_got_ocr(self, image_path: str) -> Dict:
        """Run GOT-OCR 2.0"""
        if not self.got_ocr:
            try:
                tools_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'tools')
                if tools_path not in sys.path:
                    sys.path.insert(0, tools_path)
                
                from got_ocr_local import GOTOCRLocal
                self.got_ocr = GOTOCRLocal()
            except Exception as e:
                print(f"     ❌ Failed to load GOT-OCR: {e}")
                return {"text": "", "confidence": 0, "error": f"GOT-OCR not available: {e}"}
        
        if self.got_ocr.available:
            return self.got_ocr.extract_text_from_image(image_path, ocr_type='format')
        return {"text": "", "confidence": 0, "error": "GOT-OCR not available"}
    
    def _run_easyocr(self, image_path: str) -> Dict:
        """Run EasyOCR"""
        if not self.easy_reader:
            import easyocr
            self.easy_reader = easyocr.Reader(['en'], gpu=True, verbose=False)
        
        result = self.easy_reader.readtext(image_path, detail=1, paragraph=False)
        
        if not result:
            return {"text": "", "confidence": 0}
        
        # Combine text
        texts = [text for (_, text, _) in result]
        confidences = [conf for (_, _, conf) in result]
        
        return {
            "text": " ".join(texts),
            "confidence": sum(confidences) / len(confidences) if confidences else 0,
            "method": "easyocr"
        }
    
    def _is_good_result(self, result: Dict) -> bool:
        """Check if OCR result is acceptable"""
        return (result.get("text") and 
                len(result["text"]) > 50 and 
                result.get("confidence", 0) > self.confidence_threshold)
    
    def _assess_confidence(self, result: Dict) -> str:
        """Assess confidence level"""
        confidence = result.get("confidence", 0)
        text_length = len(result.get("text", ""))
        
        if confidence > 0.8 and text_length > 100:
            return "high"
        elif confidence > 0.5 and text_length > 50:
            return "medium"
        else:
            return "low"
    
    def validate_input(self, task: Dict[str, Any]) -> bool:
        """Validate input"""
        preprocessing_result = self.state_manager.get("preprocessing_result")
        return preprocessing_result is not None
