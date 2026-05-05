"""
Simple test to debug the issue
"""
import sys
import os

# Test if image exists
image_path = "uploads/image.jpg"
print(f"Checking image: {image_path}")
print(f"Exists: {os.path.exists(image_path)}")
print(f"Absolute path: {os.path.abspath(image_path)}")

if os.path.exists(image_path):
    print(f"File size: {os.path.getsize(image_path)} bytes")
    
    # Try to read with cv2
    import cv2
    img = cv2.imread(image_path)
    if img is not None:
        print(f"Image shape: {img.shape}")
        print("✅ Image can be read")
    else:
        print("❌ Image cannot be read by OpenCV")
else:
    print("❌ Image file not found")
    print("\nPlease copy an image to uploads/image.jpg")
