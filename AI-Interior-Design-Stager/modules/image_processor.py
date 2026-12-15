import io
from PIL import Image, ImageOps

MAX_SIDE = 1280

def prepare_image(image: Image.Image) -> Image.Image:
    """Normalize orientation, convert to RGB and resize for API efficiency."""
    image = ImageOps.exif_transpose(image).convert("RGB")
    image.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
    return image

def image_to_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()

def image_dimensions(image: Image.Image) -> str:
    return f"{image.width} × {image.height}px"
