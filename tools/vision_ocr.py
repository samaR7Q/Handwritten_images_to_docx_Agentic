import os
import base64
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class VisionOCR:
    """Use multimodal LLM for better handwriting OCR"""
    
    def __init__(self):
        self.groq_key = os.getenv('GROQ_API_KEY')
        self.client = Groq(api_key=self.groq_key) if self.groq_key else None
        print("✅ Vision OCR initialized")
    
    def extract_text_from_image(self, image_path):
        """
        Use Llama 3.2 Vision (via Groq) to extract text
        """
        if not self.client:
            print("❌ Groq API not available")
            return {"text": "", "confidence": 0}
        
        try:
            # Read and encode image
            with open(image_path, 'rb') as img_file:
                image_data = base64.b64encode(img_file.read()).decode('utf-8')
            
            # Groq supports Llama vision models
            completion = self.client.chat.completions.create(
                model="meta-llama/llama-4-scout-17b-16e-instruct",  # Current Groq vision model
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": """Extract ALL text from this handwritten chemistry notes image.

Rules:
1. Transcribe EXACTLY what you see, including all text, equations, and formulas
2. Preserve structure: headings, bullet points, boxes
3. Use markdown formatting (# for headings, * for bullets)
4. For chemical formulas, use subscripts as numbers (H2O not H₂O)
5. Preserve all mathematical symbols and equations
6. For diagrams/graphs:
   - Mark their location with [DIAGRAM: brief description]
   - Example: [DIAGRAM: Graph showing pressure vs α/m with curves for different n values]
   - Describe axes, labels, and key features
7. Maintain the reading order (top to bottom, left to right)
8. Don't skip anything - transcribe everything visible
9: Do not return answers in LaTeX format.
    Write all mathematical formulas in plain text, using standard symbols.
    For example:
        Fractions as a / b
        Powers as x^2
        Subscripts as I_DC
        Integrals as integral(expression, variable, lower, upper) if needed
        Piecewise functions using words or simple if-then notation
Output only the transcribed text with diagram descriptions."""
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_data}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0.1,
                max_tokens=4000
            )
            
            extracted_text = completion.choices[0].message.content.strip()
            
            print(f"✅ Vision OCR complete")
            print(f"   Extracted {len(extracted_text)} characters")
            print(f"   Preview: {extracted_text[:100]}...")
            
            return {
                "text": extracted_text,
                "confidence": 0.95,  # Vision models are much better
                "method": "llama_vision"
            }
            
        except Exception as e:
            print(f"❌ Vision OCR error: {e}")
            return {"text": "", "confidence": 0, "error": str(e)}
    
    def draw_anatomical_pointers(self,image_path, anatomical_data, output_path):
        """
        Draw pointers/arrows pointing to anatomical structures (cleaner than bboxes)
        
        Args:
            image_path: Path to input image
            anatomical_data: Dictionary containing 'structures' list with center_point info
            output_path: Path to save annotated image
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
            import os
            import platform
            import math
            
            # Open image
            img = Image.open(image_path)
            
            # Convert RGBA to RGB if necessary
            if img.mode == 'RGBA':
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3])
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            width, height = img.size
            draw = ImageDraw.Draw(img)
            
            # Load font based on OS
            font = None
            system = platform.system()
            
            try:
                if system == "Windows":
                    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14)
                elif system == "Darwin":
                    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
                else:
                    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
            except:
                font = ImageFont.load_default()
            
            # Color palette
            colors = [
                '#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8',
                '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B739', '#52B788',
                '#FF8FAB', '#6C5CE7', '#00B894', '#FDCB6E', '#E17055'
            ]
            
            structures = anatomical_data.get('structures', [])
            
            # Calculate label positions to avoid overlap
            label_positions = []
            margin = 20  # Space from image edges
            label_spacing = 30  # Minimum space between labels
            
            for idx, structure in enumerate(structures):
                name = structure.get('name', 'Unknown')
                
                # ⭐ NEW: Handle both center_point and bbox formats
                if 'center_point' in structure:
                    # New format: direct center point [x, y]
                    center_point = structure.get('center_point', [0.5, 0.5])
                    center_x = int(center_point[0] * width)
                    center_y = int(center_point[1] * height)
                elif 'bbox' in structure:
                    # Old format: calculate center from bbox
                    bbox = structure.get('bbox', [0, 0, 1, 1])
                    center_x = int((bbox[0] + bbox[2]) / 2 * width)
                    center_y = int((bbox[1] + bbox[3]) / 2 * height)
                else:
                    # Fallback: center of image
                    center_x = width // 2
                    center_y = height // 2
                
                color = colors[idx % len(colors)]
                
                # Draw a small circle at the structure location
                marker_radius = 5
                draw.ellipse(
                    [
                        center_x - marker_radius,
                        center_y - marker_radius,
                        center_x + marker_radius,
                        center_y + marker_radius
                    ],
                    fill=color,
                    outline='white',
                    width=2
                )
                
                # Prepare label
                label = f"{idx + 1}. {name}"
                
                # Add confidence indicator if available
                if 'location_confidence' in structure:
                    conf = structure['location_confidence']
                    if conf == 'low':
                        label += " (?)"
                
                try:
                    label_bbox = draw.textbbox((0, 0), label, font=font)
                    label_width = label_bbox[2] - label_bbox[0]
                    label_height = label_bbox[3] - label_bbox[1]
                except:
                    label_width, label_height = draw.textsize(label, font=font)
                
                # Determine label position (try to place around the edges)
                # Strategy: place labels on left or right side based on structure position
                if center_x < width / 2:
                    # Structure on left, place label on left edge
                    label_x = margin
                    label_anchor = "left"
                else:
                    # Structure on right, place label on right edge
                    label_x = width - label_width - margin
                    label_anchor = "right"
                
                # Find a good Y position that doesn't overlap with other labels
                label_y = center_y - label_height // 2
                
                # Adjust to avoid overlap with previous labels
                for prev_x, prev_y, prev_w, prev_h in label_positions:
                    if abs(label_x - prev_x) < label_width + 10:  # Same column
                        if abs(label_y - prev_y) < label_spacing:
                            # Too close, move down
                            label_y = prev_y + prev_h + 5
                
                # Keep label within image bounds
                label_y = max(margin, min(label_y, height - label_height - margin))
                
                # Store this label position
                label_positions.append((label_x, label_y, label_width, label_height))
                
                # Draw line from marker to label
                # Calculate line end point (edge of label box)
                if label_anchor == "left":
                    line_end_x = label_x + label_width + 5
                else:
                    line_end_x = label_x - 5
                
                line_end_y = label_y + label_height // 2
                
                # Draw curved line (Bezier curve for smoother appearance)
                # Calculate control points for curve
                ctrl_x = (center_x + line_end_x) / 2
                
                # Draw line segments to approximate curve
                num_segments = 20
                points = []
                for i in range(num_segments + 1):
                    t = i / num_segments
                    # Quadratic Bezier curve
                    x = (1-t)**2 * center_x + 2*(1-t)*t * ctrl_x + t**2 * line_end_x
                    y = (1-t)**2 * center_y + 2*(1-t)*t * (center_y + line_end_y)/2 + t**2 * line_end_y
                    points.append((x, y))
                
                # Draw the curved line
                for i in range(len(points) - 1):
                    draw.line([points[i], points[i+1]], fill=color, width=2)
                
                # Draw small arrow at the end
                arrow_size = 8
                if label_anchor == "left":
                    arrow_points = [
                        (line_end_x, line_end_y),
                        (line_end_x - arrow_size, line_end_y - arrow_size//2),
                        (line_end_x - arrow_size, line_end_y + arrow_size//2)
                    ]
                else:
                    arrow_points = [
                        (line_end_x, line_end_y),
                        (line_end_x + arrow_size, line_end_y - arrow_size//2),
                        (line_end_x + arrow_size, line_end_y + arrow_size//2)
                    ]
                draw.polygon(arrow_points, fill=color)
                
                # Draw label background
                padding = 4
                draw.rectangle(
                    [
                        label_x - padding,
                        label_y - padding,
                        label_x + label_width + padding,
                        label_y + label_height + padding
                    ],
                    fill='black',
                    outline=color,
                    width=2
                )
                
                # Draw label text
                draw.text(
                    (label_x, label_y),
                    label,
                    fill=color,
                    font=font
                )
            
            # Add header
            header_text = f"Anatomical Analysis - {anatomical_data.get('body_region', 'Unknown').upper()}"
            try:
                header_bbox = draw.textbbox((0, 0), header_text, font=font)
                header_height = header_bbox[3] - header_bbox[1]
            except:
                _, header_height = draw.textsize(header_text, font=font)
            
            draw.rectangle([0, 0, width, header_height + 20], fill='black')
            draw.text((10, 10), header_text, fill='white', font=font)
            draw.text((width - 150, 10), f"Structures: {len(structures)}", fill='white', font=font)
            
            # Save
            output_ext = os.path.splitext(output_path)[1].lower()
            if output_ext in ['.jpg', '.jpeg']:
                img.save(output_path, 'JPEG', quality=95)
            else:
                img.save(output_path, 'PNG')
            
            print(f"✅ Annotated image saved to: {output_path}")
            print(f"   Drew {len(structures)} pointers")
            
            return output_path
            
        except Exception as e:
            print(f"❌ Error drawing annotations: {e}")
            import traceback
            traceback.print_exc()
            return None
    def extract_anatomical_info_from_image(self, image_path):
        """
        Use Llama 3.2 Vision to extract anatomical information with CENTER POINTS
        (More reliable than bboxes for VLLMs)
        """
        if not self.client:
            print("❌ Groq API not available")
            return {"structures": [], "description": "", "confidence": 0}
        
        try:
            # Read and encode image
            with open(image_path, 'rb') as img_file:
                image_data = base64.b64encode(img_file.read()).decode('utf-8')
            
            completion = self.client.chat.completions.create(
                model="meta-llama/llama-4-scout-17b-16e-instruct",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": """Analyze this medical/anatomical image and identify ALL visible anatomical structures.

    For EACH visible structure, provide:
    1. Structure name (specific anatomical term)
    2. Approximate center point in normalized coordinates [x, y] where:
    - x, y are between 0 and 1
    - (0, 0) is top-left corner
    - (1, 1) is bottom-right corner
    - Example: [0.5, 0.3] means horizontally centered, upper third vertically
    3. Brief description of the structure's appearance
    4. Confidence level (high/medium/low) for the location estimate

    IMPORTANT INSTRUCTIONS:
    - Give your BEST ESTIMATE of where each structure's CENTER is located
    - It's OK if not perfectly accurate - approximate location is fine
    - Don't give the same coordinates for different structures
    - If structures are on left/right sides, use different x coordinates
    - If structures are top/bottom, use different y coordinates

    Output format (JSON):
    {
        "image_type": "X-ray/CT/MRI/anatomical illustration/skull/etc",
        "body_region": "skull/brain/thorax/etc",
        "view": "anterior/posterior/lateral/superior/etc",
        "structures": [
            {
                "name": "Frontal bone",
                "center_point": [0.5, 0.2],
                "description": "Upper forehead region, smooth dome shape",
                "location_confidence": "high",
                "side": "midline"
            },
            {
                "name": "Left temporal bone",
                "center_point": [0.3, 0.5],
                "description": "Left side of skull, near ear region",
                "location_confidence": "medium",
                "side": "left"
            },
            {
                "name": "Right temporal bone",
                "center_point": [0.7, 0.5],
                "description": "Right side of skull, near ear region",
                "location_confidence": "medium",
                "side": "right"
            }
        ],
        "overall_description": "Brief summary of the entire image",
        "image_quality": "good/fair/poor",
        "anatomical_plane": "sagittal/coronal/axial/oblique if applicable"
    }

    Return ONLY valid JSON, no additional text or markdown."""
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_data}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0.1,
                max_tokens=4000
            )
            
            response_text = completion.choices[0].message.content.strip()
            
            # Clean JSON if wrapped in markdown
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
                response_text = response_text.strip()
            
            # Parse JSON
            import json
            result = json.loads(response_text)
            
            print(f"✅ Anatomical analysis complete")
            print(f"   Image type: {result.get('image_type', 'unknown')}")
            print(f"   Body region: {result.get('body_region', 'unknown')}")
            print(f"   Structures identified: {len(result.get('structures', []))}")
            
            # Print structure summary with points
            for idx, struct in enumerate(result.get('structures', [])[:5], 1):
                point = struct.get('center_point', [0, 0])
                conf = struct.get('location_confidence', 'unknown')
                print(f"   {idx}. {struct['name']} at point {point} (confidence: {conf})")
            if len(result.get('structures', [])) > 5:
                print(f"   ... and {len(result['structures']) - 5} more")
            # Just change the output path extension to .png

            annotated_path = self.draw_anatomical_pointers(
                image_path=image_path,
                anatomical_data=result,
                output_path="skull_annotated.png"  # Use .png instead of .jpg
            )
            return {
                "structures": result.get('structures', []),
                "image_type": result.get('image_type', ''),
                "body_region": result.get('body_region', ''),
                "view": result.get('view', ''),
                "overall_description": result.get('overall_description', ''),
                "image_quality": result.get('image_quality', ''),
                "anatomical_plane": result.get('anatomical_plane', ''),
                "confidence": 0.85,
                "method": "llama_vision_points"
            }
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing error: {e}")
            print(f"   Raw response: {response_text[:200]}...")
            return {
                "structures": [], 
                "error": f"JSON parsing failed: {str(e)}", 
                "raw_response": response_text,
                "confidence": 0
            }
        except Exception as e:
            print(f"❌ Vision analysis error: {e}")
            return {
                "structures": [], 
                "error": str(e),
                "confidence": 0
            }