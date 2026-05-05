"""
Message Bus for Inter-Agent Communication
Handles routing and delivery of messages between agents
"""
from typing import Dict, List, Optional
from queue import PriorityQueue
from datetime import datetime
import threading


class MessageBus:
    """Central message routing system for agents"""
    
    def __init__(self):
        self.agents = {}
        self.message_queue = PriorityQueue()
        self.message_history = []
        self.lock = threading.Lock()
        self.running = False
        
        print("✅ Message Bus initialized")
    
    def register_agent(self, agent_id: str, agent_instance):
        """Register an agent with the message bus"""
        with self.lock:
            self.agents[agent_id] = agent_instance
            print(f"📡 Agent '{agent_id}' registered with Message Bus")
    
    def unregister_agent(self, agent_id: str):
        """Unregister an agent"""
        with self.lock:
            if agent_id in self.agents:
                del self.agents[agent_id]
                print(f"📡 Agent '{agent_id}' unregistered")
    
    def send_message(self, message):
        """Send message to the bus"""
        # Priority queue: lower number = higher priority
        priority = -message.priority  # Invert for correct ordering
        self.message_queue.put((priority, message.timestamp, message))
        
        self.message_history.append({
            "timestamp": datetime.now().isoformat(),
            "message_id": message.id,
            "from": message.sender,
            "to": message.receiver,
            "type": message.message_type
        })
    
    def deliver_message(self, message):
        """Deliver message to recipient agent"""
        receiver_id = message.receiver
        
        with self.lock:
            if receiver_id in self.agents:
                receiver = self.agents[receiver_id]
                receiver.receive_message(message)
                message.status = "delivered"
                return True
            elif receiver_id == "broadcast":
                # Broadcast to all agents except sender
                for agent_id, agent in self.agents.items():
                    if agent_id != message.sender:
                        agent.receive_message(message)
                message.status = "delivered"
                return True
            else:
                message.status = "failed"
                print(f"⚠️ Agent '{receiver_id}' not found")
                return False
    
    def process_messages(self, max_messages: int = 100):
        """Process pending messages in the queue"""
        processed = 0
        
        while not self.message_queue.empty() and processed < max_messages:
            _, _, message = self.message_queue.get()
            self.deliver_message(message)
            processed += 1
        
        return processed
    
    def get_agent(self, agent_id: str):
        """Get agent instance by ID"""
        return self.agents.get(agent_id)
    
    def get_all_agents(self) -> Dict:
        """Get all registered agents"""
        return self.agents.copy()
    
    def get_message_history(self, limit: int = 50) -> List[Dict]:
        """Get recent message history"""
        return self.message_history[-limit:]
    
    def clear_history(self):
        """Clear message history"""
        self.message_history.clear()
