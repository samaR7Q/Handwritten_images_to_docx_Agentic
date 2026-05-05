"""
Base Agent Class for Agentic System
Provides core functionality for all agents
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid


class AgentMessage:
    """Message format for inter-agent communication"""
    
    def __init__(self, sender: str, receiver: str, message_type: str, 
                 content: Any, priority: int = 5):
        self.id = str(uuid.uuid4())
        self.sender = sender
        self.receiver = receiver
        self.message_type = message_type
        self.content = content
        self.priority = priority
        self.timestamp = datetime.now()
        self.status = "pending"
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "sender": self.sender,
            "receiver": self.receiver,
            "type": self.message_type,
            "content": self.content,
            "priority": self.priority,
            "timestamp": self.timestamp.isoformat(),
            "status": self.status
        }


class AgentBase(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, agent_id: str, agent_type: str, config: Dict = None):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.config = config or {}
        self.state = "initialized"
        self.message_queue = []
        self.history = []
        self.metrics = {
            "tasks_completed": 0,
            "tasks_failed": 0,
            "avg_processing_time": 0,
            "last_active": None
        }
        
        print(f"✅ {self.agent_type} Agent '{agent_id}' initialized")
    
    @abstractmethod
    def process(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Main processing method - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    def validate_input(self, task: Dict[str, Any]) -> bool:
        """Validate input before processing"""
        pass
    
    def receive_message(self, message: AgentMessage):
        """Receive message from another agent"""
        self.message_queue.append(message)
        self._log_event("message_received", {
            "from": message.sender,
            "type": message.message_type
        })
    
    def send_message(self, receiver: str, message_type: str, 
                    content: Any, priority: int = 5) -> AgentMessage:
        """Send message to another agent"""
        message = AgentMessage(
            sender=self.agent_id,
            receiver=receiver,
            message_type=message_type,
            content=content,
            priority=priority
        )
        self._log_event("message_sent", {
            "to": receiver,
            "type": message_type
        })
        return message
    
    def make_decision(self, options: List[Dict], criteria: Dict) -> Dict:
        """Decision-making framework for agents"""
        scored_options = []
        
        for option in options:
            score = 0
            for criterion, weight in criteria.items():
                if criterion in option:
                    score += option[criterion] * weight
            
            scored_options.append({
                "option": option,
                "score": score
            })
        
        # Sort by score descending
        scored_options.sort(key=lambda x: x["score"], reverse=True)
        
        best_option = scored_options[0]["option"] if scored_options else None
        
        self._log_event("decision_made", {
            "options_count": len(options),
            "selected": best_option.get("name") if best_option else None
        })
        
        return best_option
    
    def update_state(self, new_state: str):
        """Update agent state"""
        old_state = self.state
        self.state = new_state
        self._log_event("state_changed", {
            "from": old_state,
            "to": new_state
        })
    
    def _log_event(self, event_type: str, details: Dict):
        """Log agent events for audit trail"""
        event = {
            "timestamp": datetime.now().isoformat(),
            "agent_id": self.agent_id,
            "event_type": event_type,
            "details": details
        }
        self.history.append(event)
    
    def get_metrics(self) -> Dict:
        """Return agent performance metrics"""
        return {
            "agent_id": self.agent_id,
            "agent_type": self.agent_type,
            "state": self.state,
            "metrics": self.metrics,
            "queue_size": len(self.message_queue)
        }
    
    def reset(self):
        """Reset agent to initial state"""
        self.state = "initialized"
        self.message_queue.clear()
        self._log_event("agent_reset", {})
