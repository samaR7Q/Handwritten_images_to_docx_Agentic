"""
Diagnostic script to check system setup
"""
import os
import sys

print("🔍 System Diagnostics\n")
print("="*60)

# Check 1: Python version
print(f"✓ Python: {sys.version.split()[0]}")

# Check 2: Working directory
print(f"✓ Working Dir: {os.getcwd()}")

# Check 3: Image exists
image_path = "uploads/image.jpg"
if os.path.exists(image_path):
    print(f"✓ Image found: {image_path}")
    print(f"  Size: {os.path.getsize(image_path)} bytes")
else:
    print(f"❌ Image NOT found: {image_path}")
    print("  Please copy an image to uploads/image.jpg")

# Check 4: .env file
if os.path.exists(".env"):
    print(f"✓ .env file found")
    with open(".env", "r") as f:
        content = f.read()
        if "GROQ_API_KEY" in content and "your_" not in content:
            print(f"  ✓ GROQ_API_KEY appears to be set")
        else:
            print(f"  ⚠️  GROQ_API_KEY may not be configured")
else:
    print(f"❌ .env file NOT found")
    print("  Copy .env.example to .env and add your API key")

# Check 5: Required packages
print("\n📦 Checking packages...")
required = {
    "cv2": "opencv-python",
    "numpy": "numpy",
    "PIL": "Pillow",
    "yaml": "pyyaml",
    "dotenv": "python-dotenv",
    "groq": "groq"
}

missing = []
for module, package in required.items():
    try:
        __import__(module)
        print(f"  ✓ {package}")
    except ImportError:
        print(f"  ❌ {package} - MISSING")
        missing.append(package)

if missing:
    print(f"\n⚠️  Missing packages: {', '.join(missing)}")
    print(f"   Install with: pip install {' '.join(missing)}")

# Check 6: Phase 1 tools
print("\n🔧 Checking Phase 1 tools...")
phase1_path = "../handwriting_to_word/src"
if os.path.exists(phase1_path):
    print(f"  ✓ Phase 1 source found")
    
    # Check for OCR modules
    ocr_path = os.path.join(phase1_path, "ocr")
    if os.path.exists(ocr_path):
        print(f"  ✓ OCR modules found")
        
        # Check specific files
        files = ["vision_ocr.py", "florence_local_ocr.py", "got_ocr_local.py"]
        for f in files:
            if os.path.exists(os.path.join(ocr_path, f)):
                print(f"    ✓ {f}")
            else:
                print(f"    ❌ {f} - MISSING")
    else:
        print(f"  ❌ OCR modules NOT found")
else:
    print(f"  ❌ Phase 1 source NOT found at {phase1_path}")
    print(f"     Expected structure: task1/handwriting_to_word/src/")

# Check 7: Test image read
print("\n🖼️  Testing image read...")
if os.path.exists(image_path):
    try:
        import cv2
        img = cv2.imread(image_path)
        if img is not None:
            print(f"  ✓ OpenCV can read image")
            print(f"    Shape: {img.shape}")
        else:
            print(f"  ❌ OpenCV cannot read image (corrupted?)")
    except Exception as e:
        print(f"  ❌ Error reading image: {e}")

print("\n" + "="*60)
print("\n💡 Recommendations:")

if not os.path.exists(image_path):
    print("  1. Copy an image to uploads/image.jpg")

if not os.path.exists(".env") or "your_" in open(".env").read():
    print("  2. Configure .env with your GROQ_API_KEY")
    print("     Get free key at: https://console.groq.com/")

if missing:
    print(f"  3. Install missing packages: pip install {' '.join(missing)}")

if not os.path.exists(phase1_path):
    print("  4. Ensure Phase 1 code is in ../handwriting_to_word/")

print("\n✅ Run 'python agentic_pipeline.py uploads/image.jpg MyNotes' when ready")
