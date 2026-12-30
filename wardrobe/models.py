from django.db import models

class ClothingItem(models.Model):
    CATEGORIES = [(x, x.title()) for x in ("top", "bottom", "dress", "shoes", "outerwear", "accessory")]
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=CATEGORIES)
    color = models.CharField(max_length=40, default="unknown")
    style = models.CharField(max_length=60, blank=True, null=True)
    occasion = models.CharField(max_length=60, blank=True, null=True)
    image = models.ImageField(upload_to="closet/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def as_dict(self):
        features = {}
        if self.image:
            try:
                from app.image_features import analyze_image
                with self.image.open("rb") as image:
                    features = analyze_image(image)
            except (OSError, ValueError):
                pass
        return {**features, "id": self.id, "name": self.name, "category": self.category, "color": features.get("color", self.color) if self.color in ("", "unknown") else self.color,
                "style": self.style, "occasion": self.occasion,
                "image_url": self.image.url if self.image else None}
