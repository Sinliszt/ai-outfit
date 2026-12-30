"""Optional offline CLIP inference for garment labels and image similarity."""
from functools import lru_cache
from pathlib import Path
import logging

logger = logging.getLogger(__name__)
MODEL_DIR = Path(__file__).resolve().parent.parent / "models" / "clip-vit-base-patch32"
CATEGORIES = ["top", "bottom", "dress", "shoes", "outerwear", "accessory"]
DESCRIPTIONS = ["casual", "cool", "cute", "bold", "elegant", "vintage", "business"]
GARMENTS = {
    "T-shirt": "top", "shirt": "top", "blouse": "top", "sweater": "top",
    "hoodie": "top", "tank top": "top", "jeans": "bottom", "trousers": "bottom",
    "skirt": "bottom", "shorts": "bottom", "dress": "dress",
    "sneakers": "shoes", "boots": "shoes", "heels": "shoes", "loafers": "shoes",
    "jacket": "outerwear", "coat": "outerwear", "blazer": "outerwear",
    "handbag": "accessory", "scarf": "accessory", "belt": "accessory", "necklace": "accessory",
}


@lru_cache(maxsize=1)
def load_model():
    if not (MODEL_DIR / "pytorch_model.bin").exists() and not (MODEL_DIR / "model.safetensors").exists():
        return None
    try:
        from transformers import CLIPModel, CLIPProcessor
        model = CLIPModel.from_pretrained(str(MODEL_DIR), local_files_only=True)
        model.eval()
        processor = CLIPProcessor.from_pretrained(str(MODEL_DIR), local_files_only=True)
        return model, processor
    except Exception:
        logger.exception("Could not load local CLIP model")
        return None


def analyze(file):
    """Return suggested labels and a normalized image vector, or None if unavailable."""
    loaded = load_model()
    if not loaded:
        return None
    try:
        import torch
        from PIL import Image, ImageOps
        model, processor = loaded
        image = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
        labels = [f"a photo of a {c}" for c in GARMENTS]
        labels += [f"a {s} style outfit" for s in DESCRIPTIONS]
        inputs = processor(text=labels, images=image, return_tensors="pt", padding=True)
        with torch.inference_mode():
            output = model(**inputs)
        logits = output.logits_per_image[0].tolist()
        garment = list(GARMENTS)[max(range(len(GARMENTS)), key=lambda i: logits[i])]
        return {"category": GARMENTS[garment], "garment": garment,
                "style": DESCRIPTIONS[max(range(len(DESCRIPTIONS)), key=lambda i: logits[i + len(GARMENTS)])],
                "embedding": output.image_embeds[0].tolist()}
    except Exception:
        logger.exception("Local CLIP inference failed")
        return None


@lru_cache(maxsize=512)
def item_embedding(path, modified):
    result = analyze(path)
    return result["embedding"] if result else None


def similarity(a, b):
    if not a or not b:
        return None
    return max(0, min(100, round(sum(x*y for x,y in zip(a,b)) * 100)))


def image_similarity_for_items(items, reference_vector):
    if not reference_vector:
        return
    for item in items:
        path = item.image.path if item.image else None
        if path:
            try:
                vector = item_embedding(path, Path(path).stat().st_mtime_ns)
                yield item.pk, similarity(reference_vector, vector)
            except OSError:
                continue
