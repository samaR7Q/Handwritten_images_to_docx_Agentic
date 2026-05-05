"""
Shared State Manager for Agent Collaboration
Maintains global state and enables agent coordination
"""
from typing import Dict, Any, Optional
from datetime import datetime
import threading
import json


class StateManager:
    """Manages shared state across all agents"""
    
    def __init__(self):
        self.state = {
            "workflow_id": None,
            "current_stage": "initialized",
            "image_path": None,
            "image_metadata": {},
            "preprocessing_result": None,
            "diagram_info": None,
            "ocr_result": None,
            "qa_result": None,
            "document_path": None,
            "errors": [],
            "warnings": [],
            "decisions": [],
            "privacy_checks": [],
            "start_time": None,
            "end_time": None
        }
        self.lock = threading.Lock()
        self.version = 0
        self.history = []
        
        print("✅ State Manager initialized")
    
    def set(self, key: str, value: Any, agent_id: str = "system"):
        """Set state value with versioning"""
        with self.lock:
            old_value = self.state.get(key)
            self.state[key] = value
            self.version += 1
            
            # Record change in history
            self.history.append({
                "version": self.version,
                "timestamp": datetime.now().isoformat(),
                "agent_id": agent_id,
                "key": key,
                "old_value": str(old_value)[:100] if old_value else None,
                "new_value": str(value)[:100] if value else None
            })
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get state value"""
        with self.lock:
            return self.state.get(key, default)
    
    def update(self, updates: Dict[str, Any], agent_id: str = "system"):
        """Update multiple state values"""
        with self.lock:
            for key, value in updates.items():
                self.set(key, value, agent_id)
    
    def get_all(self) -> Dict[str, Any]:
        """Get entire state (copy)"""
        with self.lock:
            return self.state.copy()
    
    def add_error(self, error: str, agent_id: str, severity: str = "error"):
        """Add error to state"""
        error_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent_id": agent_id,
            "severity": severity,
            "message": error
        }
        
        with self.lock:
            self.state["errors"].append(error_entry)
    
    def add_warning(self, warning: str, agent_id: str):
        """Add warning to state"""
        warning_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent_id": agent_id,
            "message": warning
        }
        
        with self.lock:
            self.state["warnings"].append(warning_entry)
    
    def add_decision(self, decision: str, agent_id: str, rationale: str):
        """Record agent decision"""
        decision_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent_id": agent_id,
            "decision": decision,
            "rationale": rationale
        }
        
        with self.lock:
            self.state["decisions"].append(decision_entry)
    
    def add_privacy_check(self, check_type: str, result: bool, agent_id: str):
        """Record privacy/ethics check"""
        check_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent_id": agent_id,
            "check_type": check_type,
            "passed": result
        }
        
        with self.lock:
            self.state["privacy_checks"].append(check_entry)
    
    def get_stage(self) -> str:
        """Get current workflow stage"""
        return self.get("current_stage")
    
    def set_stage(self, stage: str, agent_id: str = "orchestrator"):
        """Set workflow stage"""
        self.set("current_stage", stage, agent_id)
    
    def has_errors(self) -> bool:
        """Check if any errors exist"""
        return len(self.state.get("errors", [])) > 0
    
    def get_errors(self) -> list:
        """Get all errors"""
        return self.state.get("errors", [])
    
    def get_history(self, limit: int = 50) -> list:
        """Get state change history"""
        return self.history[-limit:]
    
    def reset(self):
        """Reset state for new workflow"""
        with self.lock:
            self.state = {
                "workflow_id": None,
                "current_stage": "initialized",
                "image_path": None,
                "image_metadata": {},
                "preprocessing_result": None,
                "diagram_info": None,
                "ocr_result": None,
                "qa_result": None,
                "document_path": None,
                "errors": [],
                "warnings": [],
                "decisions": [],
                "privacy_checks": [],
                "start_time": None,
                "end_time": None
            }
            self.version = 0
            print("🔄 State reset")
    
    def export_state(self, filepath: str):
        """Export state to JSON file"""
        with self.lock:
            state_copy = self.state.copy()
            # Convert non-serializable objects
            state_copy["start_time"] = str(state_copy.get("start_time"))
            state_copy["end_time"] = str(state_copy.get("end_time"))
            
            with open(filepath, 'w') as f:
                json.dump(state_copy, f, indent=2)
            
            print(f"💾 State exported to {filepath}")
