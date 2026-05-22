import os
import sys
from PIL import Image

def build_pdf(image_paths, output_path):
    """
    Combines a list of image paths into a single PDF.
    Handles RGBA conversion to RGB with white background.
    """
    images = []
    for p in image_paths:
        if not os.path.exists(p):
            print(f"Warning: {p} not found.")
            continue
            
        img = Image.open(p)
        if img.mode == 'RGBA':
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])
            images.append(background)
        else:
            images.append(img.convert('RGB'))
            
    if images:
        images[0].save(output_path, "PDF", save_all=True, append_images=images[1:])
        print(f"PDF saved to {output_path}")
    else:
        print("Error: No images found to build PDF.")

if __name__ == "__main__":
    # Example usage: python build_pdf.py output.pdf page1.png page2.png ...
    if len(sys.argv) < 3:
        print("Usage: python build_pdf.py <output_pdf> <img1> <img2> ...")
    else:
        build_pdf(sys.argv[2:], sys.argv[1])
