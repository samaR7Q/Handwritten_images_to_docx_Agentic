"""
Unit tests for agents
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core import MessageBus, StateManager, ConfigManager
from agents.privacy_agent import PrivacyAgent
from agents.image_analysis_agent import ImageAnalysisAgent


def test_privacy_agent():
    """Test privacy agent initialization"""
    message_bus = MessageBus()
    state_manager = StateManager()
    config = {
        "enable_pii_detection": True,
        "enable_consent_check": True,
        "data_retention_days": 30
    }
    
    agent = PrivacyAgent(message_bus, state_manager, config)
    
    assert agent.agent_id == "privacy"
    assert agent.enable_pii_detection == True
    print("✅ Privacy agent test passed")


def test_image_analysis_agent():
    """Test image analysis agent initialization"""
    message_bus = MessageBus()
    state_manager = StateManager()
    config = {
        "enable_diagram_detection": True,
        "quality_threshold": 0.7
    }
    
    agent = ImageAnalysisAgent(message_bus, state_manager, config)
    
    assert agent.agent_id == "image_analysis"
    assert agent.enable_diagram_detection == True
    print("✅ Image analysis agent test passed")


def test_message_bus():
    """Test message bus"""
    bus = MessageBus()
    
    # Register mock agent
    class MockAgent:
        def __init__(self):
            self.messages = []
        
        def receive_message(self, message):
            self.messages.append(message)
    
    agent = MockAgent()
    bus.register_agent("test_agent", agent)
    
    assert "test_agent" in bus.get_all_agents()
    print("✅ Message bus test passed")


def test_state_manager():
    """Test state manager"""
    state = StateManager()
    
    state.set("test_key", "test_value", "test_agent")
    value = state.get("test_key")
    
    assert value == "test_value"
    assert state.version == 1
    print("✅ State manager test passed")


if __name__ == "__main__":
    print("\n🧪 Running Agent Tests...\n")
    
    test_privacy_agent()
    test_image_analysis_agent()
    test_message_bus()
    test_state_manager()
    
    print("\n✅ All tests passed!\n")
