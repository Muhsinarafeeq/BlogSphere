from io import BytesIO
from pathlib import PurePath

from django.core.files.base import ContentFile
from PIL import Image

import pillow_heif


pillow_heif.register_heif_opener()


def normalize_cover_image(uploaded_image):
    uploaded_image.seek(0)

    try:
        image = Image.open(uploaded_image)
        image_format = (image.format or "").upper()
        image.load()
    except (OSError, ValueError):
        return None

    if image_format not in ("HEIF", "HEIC"):
        uploaded_image.seek(0)
        return uploaded_image

    base_name = PurePath(uploaded_image.name).stem
    output = BytesIO()

    if getattr(image, "has_transparency_data", False):
        image = image.convert("RGBA")
    else:
        image = image.convert("RGB")

    image.thumbnail((2000, 2000))
    image.convert("RGB").save(output, format="JPEG", quality=85)

    return ContentFile(output.getvalue(), name=f"{base_name}.jpg")
