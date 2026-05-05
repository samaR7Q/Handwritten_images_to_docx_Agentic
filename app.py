"""
Streamlit Web Interface for Agentic Handwriting to Word Pipeline
"""
import streamlit as st
import os
import sys
from datetime import datetime
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from agentic_pipeline import AgenticPipeline

# Page config
st.set_page_config(
    page_title="Agentic Handwriting to Word",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    .agent-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 2px solid #667eea;
        margin: 0.5rem 0;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'pipeline' not in st.session_state:
    st.session_state.pipeline = None
if 'processed' not in st.session_state:
    st.session_state.processed = False
if 'result' not in st.session_state:
    st.session_state.result = None

# Header
st.markdown('<h1 class="main-header">🤖 Agentic Handwriting to Word Pipeline</h1>', unsafe_allow_html=True)
st.markdown("### Multi-Agent System with Ethical Compliance")

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    
    st.subheader("🤖 Agent System")
    st.info("""
    **6 Autonomous Agents:**
    1. 🔒 Privacy Agent
    2. 🖼️ Image Analysis Agent
    3. 🔍 OCR Agent
    4. ✅ QA Agent
    5. 📄 Document Agent
    6. 🎯 Orchestrator Agent
    """)
    
    st.subheader("🔐 Privacy & Ethics")
    user_consent = st.checkbox("I consent to processing", value=True)
    
    st.subheader("📊 Features")
    show_metrics = st.checkbox("Show Agent Metrics", value=True)
    show_decisions = st.checkbox("Show Agent Decisions", value=True)
    export_audit = st.checkbox("Export Audit Trail", value=False)
    
    st.divider()
    
    st.subheader("ℹ️ About")
    st.markdown("""
    **Phase 2: Agentic System**
    
    - Autonomous decision-making
    - Message-based communication
    - Ethical compliance
    - Complete audit trail
    - GDPR/HIPAA ready
    """)

# Main content
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📤 Upload Image")
    
    uploaded_file = st.file_uploader(
        "Choose an image of handwritten notes",
        type=["jpg", "jpeg", "png", "bmp"],
        help="Upload a clear image of handwritten or printed text"
    )
    
    if uploaded_file:
        # Display image
        st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
        
        # Save to uploads folder
        os.makedirs("uploads", exist_ok=True)
        timestamp = int(datetime.now().timestamp())
        image_filename = f"{timestamp}_{uploaded_file.name}"
        image_path = os.path.join("uploads", image_filename)
        
        with open(image_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        st.success(f"✅ Image saved: {image_filename}")

with col2:
    st.subheader("💾 Output Settings")
    
    output_name = st.text_input(
        "Document Name",
        value="ConvertedNotes",
        help="Name for the output Word document"
    )

# Process button
st.divider()

if uploaded_file and st.button("🚀 Convert to Word Document", type="primary", use_container_width=True):
    if not user_consent:
        st.error("❌ Please provide consent to process the image")
        st.stop()
    
    st.session_state.processed = False
    
    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Create expandable log
    with st.expander("📋 Processing Log", expanded=True):
        log_container = st.container()
        
        with log_container:
            st.write("🔧 Initializing Agentic Pipeline...")
            
            # Initialize pipeline
            if st.session_state.pipeline is None:
                try:
                    st.session_state.pipeline = AgenticPipeline()
                    st.write("✅ All agents initialized")
                except Exception as e:
                    st.error(f"❌ Failed to initialize pipeline: {e}")
                    st.stop()
            
            progress_bar.progress(10)
            
            # Process image
            st.write(f"\n📄 Processing: {uploaded_file.name}")
            st.write(f"📝 Output: {output_name}.docx")
            
            try:
                # Run pipeline
                result = st.session_state.pipeline.process_image(
                    image_path=image_path,
                    output_name=output_name,
                    user_consent=user_consent
                )
                
                progress_bar.progress(100)
                
                if result.get("success"):
                    st.session_state.processed = True
                    st.session_state.result = result
                    
                    st.write("\n" + "="*60)
                    st.write("✅ **PROCESSING COMPLETE**")
                    st.write("="*60)
                    
                    # Show metrics
                    if show_metrics:
                        metrics = result.get("metrics", {})
                        duration = metrics.get("workflow_duration", 0)
                        st.write(f"⏱️ Duration: {duration:.2f}s")
                    
                    st.balloons()
                else:
                    st.error(f"❌ Processing failed: {result.get('error')}")
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                progress_bar.progress(0)
    
    status_text.empty()

# Results section
if st.session_state.processed and st.session_state.result:
    st.divider()
    
    result = st.session_state.result
    
    # Success message
    st.markdown('<div class="success-box">', unsafe_allow_html=True)
    st.markdown("### ✅ Conversion Complete!")
    
    # Metrics
    if show_metrics:
        col_m1, col_m2, col_m3 = st.columns(3)
        
        metrics = result.get("metrics", {})
        duration = metrics.get("workflow_duration", 0)
        
        with col_m1:
            st.metric("Duration", f"{duration:.2f}s")
        with col_m2:
            st.metric("Agents", "6")
        with col_m3:
            st.metric("Status", "Success ✅")
    
    st.markdown(f"**Document:** `{result.get('document_path')}`")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Download button
    doc_path = result.get("document_path")
    if doc_path and os.path.exists(doc_path):
        with open(doc_path, "rb") as file:
            st.download_button(
                label="⬇️ Download Word Document",
                data=file,
                file_name=f"{output_name}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
    
    # Agent decisions
    if show_decisions:
        st.divider()
        st.subheader("🤖 Agent Decisions")
        
        state = st.session_state.pipeline.state_manager.get_all()
        decisions = state.get("decisions", [])
        
        if decisions:
            for decision in decisions:
                with st.expander(f"🎯 {decision.get('agent_id')} - {decision.get('decision')}"):
                    st.write(f"**Rationale:** {decision.get('rationale')}")
                    st.write(f"**Time:** {decision.get('timestamp')}")
        else:
            st.info("No decisions recorded")
    
    # Privacy checks
    st.divider()
    st.subheader("🔒 Privacy & Ethics Checks")
    
    state = st.session_state.pipeline.state_manager.get_all()
    privacy_checks = state.get("privacy_checks", [])
    
    if privacy_checks:
        cols = st.columns(len(privacy_checks))
        for idx, check in enumerate(privacy_checks):
            with cols[idx]:
                status = "✅" if check.get("passed") else "❌"
                st.metric(
                    check.get("check_type", "Check"),
                    status
                )
    
    # Export audit trail
    if export_audit:
        st.divider()
        st.subheader("📊 Audit Trail")
        
        audit_filename = f"audit_{output_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        audit_path = os.path.join("outputs", audit_filename)
        
        try:
            st.session_state.pipeline.export_audit_trail(audit_path)
            
            with open(audit_path, "r") as f:
                audit_data = f.read()
            
            st.download_button(
                label="⬇️ Download Audit Trail (JSON)",
                data=audit_data,
                file_name=audit_filename,
                mime="application/json",
                use_container_width=True
            )
            
            st.success(f"✅ Audit trail exported: {audit_filename}")
        except Exception as e:
            st.error(f"❌ Failed to export audit trail: {e}")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p><strong>Agentic Handwriting to Word Pipeline</strong></p>
    <p>Multi-Agent System with Ethical Compliance | Phase 2</p>
    <p>Made with ❤️ using Streamlit & Autonomous AI Agents</p>
</div>
""", unsafe_allow_html=True)
