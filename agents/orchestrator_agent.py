"""
Orchestrator Agent - Supervises and coordinates all agents
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.agent_base import AgentBase
from typing import Dict, Any
from datetime import datetime
import uuid


class OrchestratorAgent(AgentBase):
    """
    Supervisor agent that coordinates the entire workflow
    - Manages agent lifecycle
    - Makes strategic decisions
    - Handles error recovery
    - Ensures workflow completion
    """
    
    def __init__(self, message_bus, state_manager, config):
        super().__init__("orchestrator", "Orchestrator", config)
        self.message_bus = message_bus
        self.state_manager = state_manager
        self.max_retries = config.get("max_retries", 3)
        self.timeout = config.get("timeout", 300)
        
        # Register with message bus
        self.message_bus.register_agent(self.agent_id, self)
    
    def process(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main orchestration logic
        """
        if not self.validate_input(task):
            return {"success": False, "error": "Invalid input"}
        
        self.update_state("processing")
        workflow_id = str(uuid.uuid4())
        
        # Initialize workflow
        self.state_manager.set("workflow_id", workflow_id, self.agent_id)
        self.state_manager.set("start_time", datetime.now(), self.agent_id)
        self.state_manager.set("image_path", task.get("image_path"), self.agent_id)
        
        print(f"\n{'='*60}")
        print(f"🎯 Orchestrator: Starting workflow {workflow_id[:8]}")
        print(f"{'='*60}\n")
        
        try:
            # Stage 1: Privacy & Ethics Check
            self._execute_stage("privacy_check", task)
            
            # Stage 2: Image Analysis
            self._execute_stage("image_analysis", task)
            
            # Stage 3: OCR Processing
            self._execute_stage("ocr_processing", task)
            
            # Check if OCR succeeded
            ocr_result = self.state_manager.get("ocr_result")
            if not ocr_result or not ocr_result.get("text") or len(ocr_result.get("text", "")) < 20:
                print("\n" + "="*60)
                print("⚠️  WARNING: OCR extraction failed or returned minimal text")
                print("="*60)
                print("\n📋 Possible causes:")
                print("   1. API key not configured or invalid")
                print("      → Check .env file has GROQ_API_KEY")
                print("      → Get free key at: https://console.groq.com/")
                print("\n   2. Image quality too poor")
                print("      → Try a clearer image")
                print("      → Ensure good lighting and contrast")
                print("\n   3. Local models not available")
                print("      → Install PyTorch: pip install torch")
                print("      → Models will download on first use")
                print("\n   4. Image contains no readable text")
                print("      → Verify image has visible text")
                print("\n   5. Phase 1 tools not accessible")
                print("      → Run: python diagnose.py")
                print("="*60 + "\n")
                
                # Make strategic decision
                decision = self.make_strategic_decision("ocr_failed")
                
                if decision == "abort_workflow":
                    raise Exception("OCR failed - cannot proceed without text")
            
            # Stage 4: Quality Assurance
            self._execute_stage("quality_assurance", task)
            
            # Stage 5: Document Generation
            self._execute_stage("document_generation", task)
            
            # Finalize
            self.state_manager.set("end_time", datetime.now(), self.agent_id)
            self.state_manager.set_stage("completed", self.agent_id)
            
            result = {
                "success": True,
                "workflow_id": workflow_id,
                "document_path": self.state_manager.get("document_path"),
                "metrics": self._collect_metrics()
            }
            
            print(f"\n{'='*60}")
            print(f"✅ Orchestrator: Workflow completed successfully")
            print(f"{'='*60}\n")
            
            self.metrics["tasks_completed"] += 1
            return result
            
        except Exception as e:
            self.state_manager.add_error(str(e), self.agent_id, "critical")
            self.metrics["tasks_failed"] += 1
            
            print(f"\n❌ Orchestrator: Workflow failed - {e}\n")
            
            return {
                "success": False,
                "error": str(e),
                "workflow_id": workflow_id
            }
    
    def _execute_stage(self, stage_name: str, task: Dict):
        """Execute a workflow stage with retry logic"""
        self.state_manager.set_stage(stage_name, self.agent_id)
        print(f"📍 Stage: {stage_name.replace('_', ' ').title()}")
        
        # Map stages to agents
        agent_map = {
            "privacy_check": "privacy",
            "image_analysis": "image_analysis",
            "ocr_processing": "ocr",
            "quality_assurance": "qa",
            "document_generation": "document"
        }
        
        target_agent_id = agent_map.get(stage_name)
        if not target_agent_id:
            raise ValueError(f"Unknown stage: {stage_name}")
        
        # Get agent instance and call process directly
        target_agent = self.message_bus.get_agent(target_agent_id)
        if not target_agent:
            raise ValueError(f"Agent '{target_agent_id}' not found")
        
        # Execute agent process
        retries = 0
        while retries < self.max_retries:
            try:
                result = target_agent.process(task)
                
                if result.get("success"):
                    # Stage completed successfully
                    return
                else:
                    # Stage failed, retry
                    error = result.get("error", "Unknown error")
                    print(f"  ⚠️  Stage failed: {error}")
                    retries += 1
                    if retries < self.max_retries:
                        print(f"  🔄 Retry {retries}/{self.max_retries}")
            
            except Exception as e:
                print(f"  ⚠️  Stage error: {e}")
                retries += 1
                if retries < self.max_retries:
                    print(f"  🔄 Retry {retries}/{self.max_retries}")
        
        # If we get here, stage failed
        raise Exception(f"Stage {stage_name} failed after {self.max_retries} retries")
    
    def _collect_metrics(self) -> Dict:
        """Collect metrics from all agents"""
        metrics = {
            "workflow_duration": None,
            "agents": {}
        }
        
        start_time = self.state_manager.get("start_time")
        end_time = self.state_manager.get("end_time")
        
        if start_time and end_time:
            duration = (end_time - start_time).total_seconds()
            metrics["workflow_duration"] = duration
        
        # Collect from all agents
        for agent_id, agent in self.message_bus.get_all_agents().items():
            metrics["agents"][agent_id] = agent.get_metrics()
        
        return metrics
    
    def validate_input(self, task: Dict[str, Any]) -> bool:
        """Validate orchestrator input"""
        required_fields = ["image_path"]
        
        for field in required_fields:
            if field not in task:
                self.state_manager.add_error(
                    f"Missing required field: {field}",
                    self.agent_id
                )
                return False
        
        # Check if image exists
        image_path = task.get("image_path")
        if not os.path.exists(image_path):
            self.state_manager.add_error(
                f"Image not found: {image_path}",
                self.agent_id
            )
            return False
        
        return True
    
    def make_strategic_decision(self, situation: str) -> str:
        """Make high-level strategic decisions"""
        decisions = {
            "low_quality_image": "enhance_preprocessing",
            "ocr_failed": "try_alternative_engine",
            "low_confidence": "request_human_review",
            "privacy_violation": "abort_workflow"
        }
        
        decision = decisions.get(situation, "continue")
        
        self.state_manager.add_decision(
            decision=decision,
            agent_id=self.agent_id,
            rationale=f"Situation: {situation}"
        )
        
        return decision
