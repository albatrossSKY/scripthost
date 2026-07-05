from pathlib import Path
import shutil

def optimize_image(img_file: Path, scale: float = 0.5) -> Path:
    """
    Simulates image optimization. If Pillow (PIL) is installed, it resizes the image.
    Otherwise, it falls back to copying the file to showcase file transport.
    
    Args:
        img_file: The input image file to process.
        scale: Scale factor (between 0.1 and 1.0).
    """
    print(f"Loading input file: {img_file.name} ({img_file.stat().st_size} bytes)")
    print(f"Scale parameter set to: {scale}")
    
    output_path = img_file.parent / f"optimized_{img_file.name}"
    
    try:
        from PIL import Image
        print("Pillow library detected. Shrinking image...")
        with Image.open(img_file) as img:
            # Ensure scale is within a reasonable range
            scale = max(0.01, min(scale, 2.0))
            new_width = int(img.width * scale)
            new_height = int(img.height * scale)
            
            # Keep minimum dimensions
            new_width = max(1, new_width)
            new_height = max(1, new_height)
            
            resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            resized_img.save(output_path)
            
        print(f"Image successfully resized from {img.width}x{img.height} to {new_width}x{new_height}")
        print(f"Saved optimized output: {output_path.name}")
    except ImportError:
        print("PIL (Pillow) is not installed in the current environment.")
        print("Falling back to a standard file duplicate operation to demonstrate path returns...")
        shutil.copy2(img_file, output_path)
        print(f"Saved copy output: {output_path.name}")
        
    return output_path
