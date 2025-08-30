import os
from PIL import Image, ImageOps

def human_readable_size(num_bytes):
    if num_bytes is None:
        return "N/A"
    for unit in ["bytes", "KB", "MB", "GB", "TB"]:
        if num_bytes < 1024.0 or unit == "TB":
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.2f} TB"

def folder_size(path):
    total = 0
    for dirpath, dirnames, filenames in os.walk(path):
        for f in filenames:
            try:
                total += os.path.getsize(os.path.join(dirpath, f))
            except Exception:
                pass
    return total

def find_thumbnail(folder_path):
    """Return path to thumbnail if present, otherwise None."""
    for name in ("thumbnail.png", "thumbnail.jpg", "thumbnail.jpeg"):
        p = os.path.join(folder_path, name)
        if os.path.exists(p):
            return p
    return None

# New helper: compute a 4:3 target size that fits within max_size
def _target_4_3_size(max_size):
    """Return (w,h) with 4:3 aspect that fits within max_size (max_w, max_h)."""
    max_w, max_h = max_size
    # start with full available width
    target_w = max_w
    target_h = int(round(target_w * 3 / 4))
    # if height exceeds available height, fit by height instead
    if target_h > max_h:
        target_h = max_h
        target_w = int(round(target_h * 4 / 3))
    # ensure at least 1 pixel
    return (max(1, int(target_w)), max(1, int(target_h)))

def load_thumbnail_image(folder_path, size, image_cache=None):
    """Return a PIL.Image instance for the thumbnail (or a placeholder) with 4:3 aspect.

    size is treated as the max (width, height) available; the returned image will have
    a 4:3 aspect ratio and fit within size.
    """
    target_size = _target_4_3_size(size)
    thumbnail_path = find_thumbnail(folder_path)
    if thumbnail_path:
        
        if image_cache and (thumbnail_path in image_cache):
            return image_cache[thumbnail_path]
        
        try:
            img = Image.open(thumbnail_path).convert("RGBA")
            # center-crop and resize to exact 4:3 target size
            img = ImageOps.fit(img, target_size, Image.LANCZOS, centering=(0.5, 0.5))
            image_cache[thumbnail_path] = img
            return img
        except Exception:
            pass
    # placeholder image with neutral background (4:3)
    placeholder = Image.new("RGBA", target_size, (30, 30, 30, 255))
    return placeholder

def truncate_folder_name(name, max_chars):
    """Truncate folder name to max_chars, adding an ellipsis if truncated."""
    if not isinstance(name, str):
        name = str(name)
    if max_chars <= 0:
        return ""
    if len(name) <= max_chars:
        return name
    if max_chars <= 3:
        return name[:max_chars]
    return name[: max_chars - 3] + "..."
