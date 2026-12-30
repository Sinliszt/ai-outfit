from pathlib import Path
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from wardrobe.models import ClothingItem

SEEDS = [
    ("White T-shirt", "top", "white", "casual", "day to day", "White-tshirt.jpg"),
    ("Blue jeans", "bottom", "blue", "casual", "day to day", "Jeans.jpg"),
    ("White sneakers", "shoes", "white", "casual", "day to day", "Fashion-shoes-white-snickers_(23699823403).jpg"),
    ("Raffia handbag", "accessory", "beige", "vintage", "day to day", "Raffia_hand_bag.jpg"),
    ("Fashion jacket", "outerwear", "black", "elegant", "business", "ACM-Fashion-Jacket-03866.jpg"),
]

class Command(BaseCommand):
    help = "Add the bundled sample clothing photos to the local wardrobe."

    def handle(self, *args, **options):
        folder = Path(__file__).resolve().parents[2] / "seed_images"
        for name, category, color, style, occasion, filename in SEEDS:
            item, created = ClothingItem.objects.get_or_create(
                name=name, category=category,
                defaults={"color": color, "style": style, "occasion": occasion})
            if not item.image:
                item.image.save(filename, ContentFile((folder / filename).read_bytes()), save=True)
            self.stdout.write(f"{'Added' if created else 'Kept'} {name}")
