"""
Main Agentic Pipeline System
Coordinates all agents for handwriting to Word conversion
"""
import sys
import os
from datetime import datetime

# Add paths
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../handwriting_to_word/src'))

from core import MessageBus, StateManager, ConfigManager
from agents.orchestrator_agent import OrchestratorAgent
from agents.image_analysis_agent import ImageAnalysisAgent
from agents.ocr_agent import OCRAgent
from agents.qa_agent import QAAgent
from agents.document_agent import DocumentAgent
from agents.privacy_agent import PrivacyAgent


class AgenticPipeline:
    """
    Main agentic pipeline system
    Manages agent lifecycle and coordination
    """
    
    def __init__(self, config_dir: str = "config"):
        print("\n" + "="*60)
        print("🤖 AGENTIC HANDWRITING TO WORD PIPELINE")
        print("="*60 + "\n")
        
        # Initialize core components
        self.config_manager = ConfigManager(config_dir)
        self.message_bus = MessageBus()
        self.state_manager = StateManager()
        
        # Load configurations
        self.agent_configs = self.config_manager.load_config("agents")
        
        # Initialize agents
        self._initialize_agents()
        
        print("\n✅ Agentic Pipeline Ready!\n")
    
    def _initialize_agents(self):
        """Initialize all agents"""
        print("📦 Initializing Agents...")
        
        # Get agent configs
        agents_config = self.agent_configs.get("agents", {})
        
        # Initialize each agent
        self.privacy_agent = PrivacyAgent(
            self.message_bus,
            self.state_manager,
            agents_config.get("privacy", {})
        )
        
        self.image_agent = ImageAnalysisAgent(
            self.message_bus,
            self.state_manager,
            agents_config.get("image_analysis", {})
        )
        
        self.ocr_agent = OCRAgent(
            self.message_bus,
            self.state_manager,
            agents_config.get("ocr", {})
        )
        
        self.qa_agent = QAAgent(
            self.message_bus,
            self.state_manager,
            agents_config.get("qa", {})
        )
        
        self.document_agent = DocumentAgent(
            self.message_bus,
            self.state_manager,
            agents_config.get("document", {})
        )
        
        self.orchestrator = OrchestratorAgent(
            self.message_bus,
            self.state_manager,
            agents_config.get("orchestrator", {})
        )
        
        print("✅ All agents initialized\n")
    
    def process_image(self, image_path: str, output_name: str = "converted_notes",
                     user_consent: bool = True) -> dict:
        """
        Process image through agentic pipeline
        
        Args:
            image_path: Path to input image
            output_name: Name for output document
            user_consent: User consent for processing
            
        Returns:
            dict with processing results
        """
        # Reset state for new workflow
        self.state_manager.reset()
        
        # Create task
        task = {
            "image_path": image_path,
            "title": output_name,
            "user_consent": user_consent,
            "timestamp": datetime.now().isoformat()
        }
        
        print(f"📄 Processing: {os.path.basename(image_path)}")
        print(f"📝 Output Name: {output_name}\n")
        
        # Start orchestrator
        result = self.orchestrator.process(task)
        
        if result.get("success"):
            print("\n" + "="*60)
            print("✅ PROCESSING COMPLETE")
            print("="*60)
            print(f"📄 Document: {result.get('document_path')}")
            print(f"⏱️  Duration: {result.get('metrics', {}).get('workflow_duration', 0):.2f}s")
            print("="*60 + "\n")
        else:
            print("\n" + "="*60)
            print("❌ PROCESSING FAILED")
            print("="*60)
            print(f"Error: {result.get('error')}")
            print("="*60 + "\n")
        
        return result
    
    def get_metrics(self) -> dict:
        """Get system metrics"""
        return {
            "agents": {
                agent_id: agent.get_metrics()
                for agent_id, agent in self.message_bus.get_all_agents().items()
            },
            "state": self.state_manager.get_all(),
            "message_history": self.message_bus.get_message_history()
        }
    
    def export_audit_trail(self, filepath: str):
        """Export complete audit trail"""
        self.state_manager.export_state(filepath)
        print(f"📊 Audit trail exported to: {filepath}")


def main():
    """CLI interface"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Agentic Handwriting to Word Converter'
    )
    parser.add_argument('image_path', help='Path to image file')
    parser.add_argument('output_name', nargs='?', default='converted_notes',
                       help='Output document name')
    parser.add_argument('--no-consent', action='store_true',
                       help='Skip consent check (not recommended)')
    parser.add_argument('--export-audit', type=str,
                       help='Export audit trail to file')
    
    args = parser.parse_args()
    
    # Validate image exists
    if not os.path.exists(args.image_path):
        print(f"❌ Error: Image not found: {args.image_path}")
        sys.exit(1)
    
    # Initialize pipeline
    pipeline = AgenticPipeline()
    
    # Process image
    result = pipeline.process_image(
        args.image_path,
        args.output_name,
        user_consent=not args.no_consent
    )
    
    # Export audit trail if requested
    if args.export_audit:
        pipeline.export_audit_trail(args.export_audit)
    
    # Exit with appropriate code
    sys.exit(0 if result.get("success") else 1)


if __name__ == "__main__":
    main()
