"""Local color and visual cues from a garment photo. Style cues are estimates."""
import colorsys
from PIL import Image, ImageOps

PALETTE = {
    "black": (25, 25, 25), "white": (245, 245, 245), "gray": (130, 130, 130),
    "beige": (205, 183, 146), "brown": (105, 67, 43), "navy": (35, 48, 85),
    "blue": (55, 115, 205), "green": (65, 135, 75), "red": (195, 45, 48),
    "pink": (225, 135, 165), "purple": (130, 75, 165),
    "yellow": (235, 195, 50), "orange": (225, 120, 45),
}


def analyze_image(file):
    """Estimate dominant garment color using the center of a photo."""
    image = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    w, h = image.size
    image = image.crop((w * .2, h * .2, w * .8, h * .8)).resize((48, 48))
    quantized = image.quantize(colors=8)
    counts = sorted(quantized.getcolors(), reverse=True)
    palette = quantized.getpalette()
    rgb = tuple(palette[counts[0][1] * 3:counts[0][1] * 3 + 3])
    color = min(PALETTE, key=lambda key: sum((a-b)**2 for a, b in zip(rgb, PALETTE[key])))
    _, saturation, brightness = colorsys.rgb_to_hsv(*(v / 255 for v in rgb))
    cues = ["neutral"] if saturation < .18 else ["colorful"] if saturation > .55 else ["muted"]
    if brightness < .35:
        cues.append("dark")
    elif brightness > .8:
        cues.append("light")
    gray = image.convert("L")
    pixels = gray.load()
    edges = sum(abs(pixels[x,y] - pixels[x+1,y]) for y in range(48) for x in range(47)) / (48*47)
    cues.append("textured" if edges > 20 else "simple")
    return {"color": color, "rgb": list(rgb), "visual_cues": cues}
