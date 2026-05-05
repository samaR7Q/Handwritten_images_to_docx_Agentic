"""
Image Analysis Agent - Autonomous image preprocessing and analysis
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.agent_base import AgentBase
from typing import Dict, Any
import cv2
import numpy as np
from PIL import Image


class ImageAnalysisAgent(AgentBase):
    """
    Autonomous agent for image analysis and preprocessing
    - Assesses image quality
    - Makes preprocessing decisions
    - Detects diagrams autonomously
    - Determines optimal processing strategy
    """
    
    def __init__(self, message_bus, state_manager, config):
        super().__init__("image_analysis", "ImageAnalysis", config)
        self.message_bus = message_bus
        self.state_manager = state_manager
        self.enable_diagram_detection = config.get("enable_diagram_detection", True)
        self.quality_threshold = config.get("quality_threshold", 0.7)
        
        self.message_bus.register_agent(self.agent_id, self)
        self.temp_dir = "temp"
        os.makedirs(self.temp_dir, exist_ok=True)
    
    def process(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Main processing logic"""
        if not self.validate_input(task):
            error_msg = "Invalid input - image path missing or not found"
            print(f"  ❌ Image Analysis Agent: {error_msg}")
            return {"success": False, "error": error_msg}
        
        self.update_state("analyzing")
        image_path = task.get("image_path") or self.state_manager.get("image_path")
        
        print(f"  🖼️  Image Analysis Agent: Processing {os.path.basename(image_path)}")
        
        try:
            # Step 1: Assess image quality
            quality_score = self._assess_quality(image_path)
            print(f"     Quality Score: {quality_score:.2f}")
            
            # Step 2: Make preprocessing decision
            preprocessing_strategy = self._decide_preprocessing_strategy(quality_score)
            print(f"     Strategy: {preprocessing_strategy}")
            
            self.state_manager.add_decision(
                decision=f"preprocessing_strategy: {preprocessing_strategy}",
                agent_id=self.agent_id,
                rationale=f"Quality score: {quality_score:.2f}"
            )
            
            # Step 3: Apply preprocessing
            preprocessed_path = self._apply_preprocessing(image_path, preprocessing_strategy)
            print(f"     Preprocessed: {os.path.basename(preprocessed_path)}")
            
            # Step 4: Detect diagrams (if enabled)
            diagram_info = None
            if self.enable_diagram_detection:
                diagram_info = self._detect_diagrams(image_path)
                if diagram_info.get("has_diagrams"):
                    print(f"     Diagrams: {len(diagram_info.get('diagram_regions', []))} detected")
                else:
                    print(f"     Diagrams: None detected")
            
            # Store results in shared state
            result = {
                "original_path": image_path,
                "preprocessed_path": preprocessed_path,
                "quality_score": quality_score,
                "strategy": preprocessing_strategy,
                "diagram_info": diagram_info
            }
            
            self.state_manager.set("preprocessing_result", result, self.agent_id)
            self.state_manager.set("diagram_info", diagram_info, self.agent_id)
            
            self.metrics["tasks_completed"] += 1
            self.update_state("completed")
            
            print(f"  ✅ Image Analysis Agent: Completed successfully")
            
            return {"success": True, "result": result}
            
        except Exception as e:
            error_msg = f"Processing failed: {str(e)}"
            print(f"  ❌ Image Analysis Agent: {error_msg}")
            self.state_manager.add_error(error_msg, self.agent_id)
            self.metrics["tasks_failed"] += 1
            return {"success": False, "error": error_msg}
    
    def _assess_quality(self, image_path: str) -> float:
        """Assess image quality using multiple metrics"""
        img = cv2.imread(image_path)
        if img is None:
            return 0.0
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Metric 1: Sharpness (Laplacian variance)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        sharpness_score = min(laplacian_var / 500, 1.0)
        
        # Metric 2: Contrast
        contrast = gray.std() / 128.0
        contrast_score = min(contrast, 1.0)
        
        # Metric 3: Brightness
        brightness = gray.mean() / 255.0
        brightness_score = 1.0 - abs(brightness - 0.5) * 2
        
        # Combined score
        quality_score = (sharpness_score * 0.4 + 
                        contrast_score * 0.4 + 
                        brightness_score * 0.2)
        
        return quality_score
    
    def _decide_preprocessing_strategy(self, quality_score: float) -> str:
        """Autonomous decision on preprocessing strategy"""
        options = [
            {
                "name": "minimal",
                "quality_requirement": 0.8,
                "score": quality_score if quality_score >= 0.8 else 0
            },
            {
                "name": "adaptive",
                "quality_requirement": 0.5,
                "score": quality_score if 0.5 <= quality_score < 0.8 else 0
            },
            {
                "name": "aggressive",
                "quality_requirement": 0.0,
                "score": quality_score if quality_score < 0.5 else 0
            }
        ]
        
        # Use decision framework
        criteria = {"score": 1.0}
        best_option = self.make_decision(options, criteria)
        
        return best_option.get("name", "adaptive")
    
    def _apply_preprocessing(self, image_path: str, strategy: str) -> str:
        """Apply preprocessing based on strategy"""
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        if strategy == "minimal":
            # Just resize if needed
            height, width = gray.shape
            if max(height, width) > 2000:
                scale = 2000 / max(height, width)
                new_size = (int(width * scale), int(height * scale))
                processed = cv2.resize(gray, new_size)
            else:
                processed = gray
        
        elif strategy == "adaptive":
            # Denoise + adaptive threshold
            denoised = cv2.fastNlMeansDenoising(gray, None, h=7)
            processed = cv2.adaptiveThreshold(
                denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 11, 2
            )
        
        else:  # aggressive
            # Heavy denoising + morphology
            denoised = cv2.fastNlMeansDenoising(gray, None, h=10)
            binary = cv2.adaptiveThreshold(
                denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 15, 3
            )
            kernel = np.ones((2, 2), np.uint8)
            processed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        # Save preprocessed image
        output_path = os.path.join(self.temp_dir, "preprocessed.png")
        cv2.imwrite(output_path, processed)
        
        return output_path
    
    def _detect_diagrams(self, image_path: str) -> Dict:
        """Detect diagram regions in image"""
        img = cv2.imread(image_path)
        if img is None:
            return {"has_diagrams": False, "diagram_regions": []}
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Edge detection
        edges = cv2.Canny(gray, 30, 100)
        kernel = np.ones((3, 3), np.uint8)
        dilated = cv2.dilate(edges, kernel, iterations=2)
        
        # Find contours
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        h, w = gray.shape
        min_area = (w * h) * 0.02
        max_area = (w * h) * 0.5
        
        diagram_regions = []
        
        for i, contour in enumerate(contours):
            x, y, w_box, h_box = cv2.boundingRect(contour)
            area = w_box * h_box
            
            if min_area < area < max_area:
                aspect_ratio = w_box / h_box if h_box > 0 else 0
                
                if 0.3 < aspect_ratio < 3.0:
                    # Extract and save diagram
                    diagram_img = img[y:y+h_box, x:x+w_box]
                    diagram_path = os.path.join(self.temp_dir, f"diagram_{i}.png")
                    cv2.imwrite(diagram_path, diagram_img)
                    
                    diagram_regions.append({
                        "id": i,
                        "bbox": (x, y, w_box, h_box),
                        "path": diagram_path,
                        "area": area,
                        "center_y": y + h_box // 2
                    })
        
        return {
            "has_diagrams": len(diagram_regions) > 0,
            "diagram_regions": diagram_regions,
            "count": len(diagram_regions)
        }
    
    def validate_input(self, task: Dict[str, Any]) -> bool:
        """Validate input"""
        image_path = task.get("image_path") or self.state_manager.get("image_path")
        
        if not image_path:
            print(f"     ❌ Validation failed: No image path provided")
            return False
        
        if not os.path.exists(image_path):
            print(f"     ❌ Validation failed: Image not found at {image_path}")
            self.state_manager.add_error(
                f"Image not found: {image_path}",
                self.agent_id
            )
            return False
        
        print(f"     ✓ Validation passed: {image_path}")
        return True
