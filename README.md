# 🤖 Agentic Handwriting to Word Pipeline

Transform handwritten notes into editable Word documents using autonomous AI agents with built-in ethical compliance and professional practices.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🌟 Features

### Multi-Agent System
- **6 Autonomous Agents** working collaboratively
- **Message-based communication** for coordination
- **Shared state management** with versioning
- **Self-healing** with automatic retry logic
- **Intelligent decision-making** at each stage

### Ethical & Legal Compliance
- ✅ **Privacy Agent** - PII detection and data protection
- ✅ **User Consent** - Explicit consent verification
- ✅ **Data Retention** - Configurable cleanup policies
- ✅ **Audit Trail** - Complete processing history
- ✅ **GDPR/HIPAA** - Compliance ready

### Professional Practices
- ✅ **YAML Configuration** - Easy customization
- ✅ **Comprehensive Logging** - Full transparency
- ✅ **Testing Framework** - Unit and integration tests
- ✅ **Documentation** - Complete technical docs
- ✅ **Metrics & Monitoring** - Agent performance tracking

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd handwriting_agentic_pipeline

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

### Get API Key

Get a free API key from [Groq Console](https://console.groq.com/)

### Run Web Interface

```bash
streamlit run app.py
```

Open browser at `http://localhost:8501`

### Run CLI

```bash
python agentic_pipeline.py uploads/image.jpg MyNotes
```

## 📖 Usage

### Web Interface (Recommended)

1. **Launch**: `streamlit run app.py`
2. **Upload**: Drag & drop your handwritten notes image
3. **Configure**: Set document name and options
4. **Convert**: Click "Convert to Word Document"
5. **Download**: Get your formatted Word document

### Command Line

```bash
# Basic usage
python agentic_pipeline.py <image_path> <output_name>

# Example
python agentic_pipeline.py uploads/notes.jpg ChemistryNotes

# With audit trail
python agentic_pipeline.py uploads/notes.jpg Notes --export-audit audit.json
```

### Python API

```python
from agentic_pipeline import AgenticPipeline

# Initialize
pipeline = AgenticPipeline()

# Process image
result = pipeline.process_image(
    image_path="uploads/notes.jpg",
    output_name="MyNotes",
    user_consent=True
)

# Check result
if result["success"]:
    print(f"Document: {result['document_path']}")
    
# Export audit trail
pipeline.export_audit_trail("audit.json")
```

## 🏗️ Architecture

### Agent System

```
                    Orchestrator Agent
                            ↓
        ┌───────────────────┼───────────────────┐
        ↓                   ↓                   ↓
    Privacy → Image Analysis → OCR → QA → Document
        ↑                                       ↓
        └──────────── Message Bus ──────────────┘
                         ↕
                  State Manager
```

### Agents

1. **Orchestrator Agent** - Coordinates workflow
2. **Privacy Agent** - Ensures ethical compliance
3. **Image Analysis Agent** - Preprocesses images
4. **OCR Agent** - Extracts text intelligently
5. **QA Agent** - Validates and corrects output
6. **Document Agent** - Generates Word documents

## ⚙️ Configuration

Edit `config/agents.yaml`:

```yaml
agents:
  ocr:
    prefer_local: false
    confidence_threshold: 0.5
    engines: [api, florence, got, easyocr]
  
  privacy:
    enable_pii_detection: true
    data_retention_days: 30
```

## 📊 Features Comparison

| Feature | Traditional Pipeline | Agentic System |
|---------|---------------------|----------------|
| Decision Making | Hardcoded | Autonomous |
| Error Recovery | Basic | Multi-level |
| Transparency | Limited | Complete |
| Ethics | None | Built-in |
| Monitoring | Logs | Full metrics |
| Scalability | Limited | High |

## 🔒 Privacy & Ethics

### Built-in Protections
- PII detection (email, phone, SSN, etc.)
- User consent verification
- Data retention policies
- Complete audit trail
- GDPR/HIPAA compliance

### Transparency
- All agent decisions logged
- Rationale provided for each decision
- Exportable audit trail
- No hidden processing

## 📁 Project Structure

```
handwriting_agentic_pipeline/
├── agents/              # 6 autonomous agents
├── core/                # Core infrastructure
├── tools/               # OCR engines
├── config/              # Configuration files
├── docs/                # Documentation
├── tests/               # Test suite
├── app.py               # Streamlit web interface
├── agentic_pipeline.py  # CLI interface
└── requirements.txt     # Dependencies
```

## 🧪 Testing

```bash
# Run all tests
python tests/test_agents.py

# Run diagnostics
python diagnose.py
```

## 📚 Documentation

- [Architecture](docs/ARCHITECTURE.md) - System design details
- [Comparison](docs/COMPARISON.md) - Phase 1 vs Phase 2
- [Ethics & Compliance](docs/ETHICS_AND_COMPLIANCE.md) - Legal guidelines
- [Troubleshooting](TROUBLESHOOTING.md) - Common issues

## 🛠️ Requirements

- Python 3.8+
- 2-8GB RAM (depending on models)
- Optional: CUDA GPU for local models
- Groq API key (free tier available)

## 🤝 Contributing

This is an academic project demonstrating agentic AI principles. Contributions welcome!

## 📝 License

MIT License - See LICENSE file for details

## 🎓 Academic Context

This project demonstrates:
- **Agentic AI** - Autonomous agents with decision-making
- **Professional Practices** - Configuration, logging, testing
- **Ethical AI** - Privacy, transparency, accountability
- **Legal Compliance** - GDPR, HIPAA, data protection

## 🙏 Acknowledgments

- **Groq** - Fast LLM inference API
- **Florence-2** - Microsoft's vision model
- **GOT-OCR 2.0** - Advanced OCR model
- **Streamlit** - Web interface framework

## 📧 Support

For issues or questions:
1. Check [Troubleshooting Guide](TROUBLESHOOTING.md)
2. Run diagnostics: `python diagnose.py`
3. Review documentation in `docs/`

## 🚀 Quick Links

- [Get Started](QUICKSTART.md)
- [Troubleshooting](TROUBLESHOOTING.md)
- [API Documentation](docs/ARCHITECTURE.md)
- [Groq Console](https://console.groq.com/)

---

**Made with ❤️ using Python and Autonomous AI Agents**

*Transform your handwritten notes into professional documents with ethical AI!*
