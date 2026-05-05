# Quick Start Guide

## 5-Minute Setup

### 1. Install Dependencies

```bash
cd task1/handwriting_agentic_pipeline
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
# Copy environment template
copy .env.example .env

# Edit .env and add your Groq API key
notepad .env
```

Add your key:
```
GROQ_API_KEY=your_actual_key_here
```

Get a free key at: https://console.groq.com/

### 3. Run Your First Conversion

```bash
# Copy an image to uploads folder
copy path\to\your\image.jpg uploads\

# Run the pipeline
python agentic_pipeline.py uploads\image.jpg MyNotes
```

## What Happens?

The system will:
1. ✅ Check privacy and consent
2. 🖼️ Analyze and preprocess image
3. 🔍 Extract text using optimal OCR
4. ✨ Correct and structure content
5. 📄 Generate Word document

Output: `outputs/MyNotes_YYYYMMDD_HHMMSS.docx`

## Example Output

```
🤖 AGENTIC HANDWRITING TO WORD PIPELINE
============================================================

📦 Initializing Agents...
✅ Privacy Agent 'privacy' initialized
✅ ImageAnalysis Agent 'image_analysis' initialized
✅ OCR Agent 'ocr' initialized
✅ QualityAssurance Agent 'qa' initialized
✅ DocumentGeneration Agent 'document' initialized
✅ Orchestrator Agent 'orchestrator' initialized
✅ All agents initialized

✅ Agentic Pipeline Ready!

📄 Processing: chemistry_notes.jpg
📝 Output Name: ChemistryNotes

============================================================
🎯 Orchestrator: Starting workflow a1b2c3d4
============================================================

📍 Stage: Privacy Check
  🔒 Privacy Agent: Performing compliance checks...
     ✓ User Consent: Verified
     ✓ PII Detection: No sensitive data
     ✓ Data Retention: 30 days
     ✓ Ethical Usage: Compliant

📍 Stage: Image Analysis
  🖼️  Image Analysis Agent: Processing chemistry_notes.jpg
     Quality Score: 0.78
     Strategy: adaptive
     Diagrams: 2 detected

📍 Stage: OCR Processing
  🔍 OCR Agent: Analyzing image characteristics...
     Selected Engine: florence
     Method: florence_local
     Confidence: 85.00%
     Text Length: 1247 chars

📍 Stage: Quality Assurance
  ✅ QA Agent: Validating OCR output...
     Validation: passed
     Corrections Applied: Yes
     Structured: Yes

📍 Stage: Document Generation
  📄 Document Agent: Generating Word document...
     Saved: outputs/ChemistryNotes_20240505_210000.docx

============================================================
✅ PROCESSING COMPLETE
============================================================
📄 Document: outputs/ChemistryNotes_20240505_210000.docx
⏱️  Duration: 12.34s
============================================================
```

## Advanced Usage

### Export Audit Trail

```bash
python agentic_pipeline.py image.jpg Notes --export-audit audit.json
```

### Python API

```python
from agentic_pipeline import AgenticPipeline

pipeline = AgenticPipeline()

result = pipeline.process_image(
    image_path="uploads/notes.jpg",
    output_name="MyNotes",
    user_consent=True
)

if result["success"]:
    print(f"✅ Document: {result['document_path']}")
    
    # Get metrics
    metrics = pipeline.get_metrics()
    print(f"Duration: {metrics['workflow_duration']}s")
```

### Configuration

Edit `config/agents.yaml`:

```yaml
agents:
  ocr:
    prefer_local: true  # Use local models first
    confidence_threshold: 0.7  # Higher quality threshold
```

## Troubleshooting

### "No module named 'core'"
```bash
# Make sure you're in the right directory
cd task1/handwriting_agentic_pipeline
python agentic_pipeline.py ...
```

### "GROQ_API_KEY not found"
```bash
# Check .env file exists and has your key
type .env
```

### "Image not found"
```bash
# Use full path or copy to uploads/
python agentic_pipeline.py "C:\full\path\to\image.jpg" Notes
```

### OCR fails
- Check image quality (not blurry, good lighting)
- Try different image (test with printed text first)
- Check API key is valid

## Next Steps

1. **Read Documentation**: See `docs/` folder
2. **Try Different Images**: Test with various handwriting styles
3. **Customize Agents**: Edit `config/agents.yaml`
4. **Review Audit Trail**: Use `--export-audit` flag
5. **Explore Code**: Check `agents/` folder

## Support

- Architecture: `docs/ARCHITECTURE.md`
- Comparison: `docs/COMPARISON.md`
- Ethics: `docs/ETHICS_AND_COMPLIANCE.md`
- Full README: `README.md`

---

**Ready to convert your handwritten notes!** 🚀
