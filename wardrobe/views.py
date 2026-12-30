import json
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.core.exceptions import ValidationError
from .models import ClothingItem
from app.recommender import recommend, CATEGORIES

MAX_IMAGE_BYTES = 8 * 1024 * 1024

def home(request):
    return render(request, "wardrobe/home.html", {"items": ClothingItem.objects.all().order_by("name"), "categories": sorted(CATEGORIES)})

def results(request):
    return render(request, "wardrobe/results.html")

def health(request):
    return JsonResponse({"status": "ok"})

def serialize(items):
    return [item.as_dict() for item in items]

@csrf_exempt
def closet_items(request):
    if request.method == "GET":
        return JsonResponse(serialize(ClothingItem.objects.all()), safe=False)
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)
    try:
        data = json.loads(request.body)
        if data.get("category") not in CATEGORIES:
            return JsonResponse({"error": f"category must be one of {sorted(CATEGORIES)}"}, status=422)
        item = ClothingItem.objects.create(**{k: data[k] for k in ("name", "category", "color", "style", "occasion") if k in data})
        return JsonResponse(item.as_dict(), status=201)
    except (ValueError, TypeError, KeyError):
        return JsonResponse({"error": "Provide valid JSON with a name and category"}, status=400)

@csrf_exempt
def closet_item(request, item_id):
    try:
        item = ClothingItem.objects.get(pk=item_id)
    except ClothingItem.DoesNotExist:
        return JsonResponse({"error": "Item not found"}, status=404)
    if request.method == "DELETE":
        result = item.as_dict(); item.delete(); return JsonResponse(result)
    return JsonResponse({"error": "Method not allowed"}, status=405)

@csrf_exempt
def item_image(request, item_id):
    if request.method != "POST": return JsonResponse({"error": "Method not allowed"}, status=405)
    try: item = ClothingItem.objects.get(pk=item_id)
    except ClothingItem.DoesNotExist: return JsonResponse({"error": "Item not found"}, status=404)
    image = request.FILES.get("image")
    if not image: return JsonResponse({"error": "Image field required"}, status=400)
    if image.content_type not in ("image/jpeg", "image/png", "image/webp"): return JsonResponse({"error": "Upload JPEG, PNG, or WebP"}, status=415)
    if image.size > MAX_IMAGE_BYTES: return JsonResponse({"error": "Image must be 8 MB or smaller"}, status=413)
    item.image = image; item.save(update_fields=["image"])
    return JsonResponse({"id": item.id, "image_url": item.image.url})

def recommendations(request):
    if request.method != "POST": return JsonResponse({"error": "Method not allowed"}, status=405)
    try: data = json.loads(request.body or b"{}")
    except ValueError: return JsonResponse({"error": "Invalid JSON"}, status=400)
    try: limit = max(1, min(20, int(data.get("limit", 5))))
    except (ValueError, TypeError): return JsonResponse({"error": "limit must be an integer"}, status=422)
    outfits = recommend(serialize(ClothingItem.objects.all()), data.get("occasion"), limit)
    return JsonResponse({"outfits": outfits})

@csrf_exempt
def from_photo(request):
    if request.method != "POST": return JsonResponse({"error": "Method not allowed"}, status=405)
    from app.image_features import analyze_image
    from app.vision import analyze, image_similarity_for_items
    objects = list(ClothingItem.objects.all())
    items = serialize(objects)
    anchor = request.POST.get("anchor_id") or None
    image = request.FILES.get("image")
    vision_result = None
    if image:
        if image.size > MAX_IMAGE_BYTES: return JsonResponse({"error": "Image must be 8 MB or smaller"}, status=413)
        try:
            features = analyze_image(image)
        except (OSError, ValueError):
            return JsonResponse({"error": "Could not read this image"}, status=400)
        image.seek(0)
        vision_result = analyze(image)
        category = request.POST.get("category") or (vision_result or {}).get("category", "top")
        if category not in CATEGORIES: return JsonResponse({"error": "Choose a valid category"}, status=400)
        reference = {"id": "reference", "name": "Your reference piece", "category": category,
                     "style": (vision_result or {}).get("style") or request.POST.get("mood") or None, **features}
        items.append(reference)
        anchor = "reference"
    elif not anchor or not any(str(i["id"]) == str(anchor) for i in items):
        return JsonResponse({"error": "Choose a wardrobe piece or upload a photo"}, status=400)
    if not image:
        selected = next((obj for obj in objects if str(obj.pk) == str(anchor)), None)
        if selected and selected.image:
            with selected.image.open("rb") as source:
                vision_result = analyze(source)
    if vision_result:
        scores = dict(image_similarity_for_items(objects, vision_result["embedding"]))
        for item in items:
            item["visual_similarity"] = scores.get(item["id"])
    outfits = recommend(items, request.POST.get("occasion"), 5, anchor, request.POST.get("mood"), request.POST.get("outerwear") or None)
    return JsonResponse({"outfits": outfits, "vision_used": bool(vision_result),
                         "suggested_style": vision_result["style"] if vision_result else None})

@csrf_exempt
def analyze_photo(request):
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)
    image = request.FILES.get("image")
    if not image or image.content_type not in ("image/jpeg", "image/png", "image/webp"):
        return JsonResponse({"error": "Upload a JPEG, PNG, or WebP photo"}, status=400)
    if image.size > MAX_IMAGE_BYTES:
        return JsonResponse({"error": "Image must be 8 MB or smaller"}, status=413)
    from app.image_features import analyze_image
    from app.vision import analyze
    try:
        features = analyze_image(image)
        image.seek(0)
        vision = analyze(image)
    except (OSError, ValueError):
        return JsonResponse({"error": "Could not read this photo"}, status=400)
    if not vision:
        return JsonResponse({"error": "Local vision model is unavailable. Check the Django terminal."}, status=503)
    name = f"{features['color'].title()} {vision['garment']}"
    return JsonResponse({"name": name, "category": vision["category"], "color": features["color"],
                         "style": vision["style"]})


@csrf_exempt
def wardrobe_page(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        category = request.POST.get("category", "")
        if not name or category not in CATEGORIES:
            return render(request, "wardrobe/closet.html", {"items": ClothingItem.objects.all(), "error": "Add a name and choose a valid category."})
        image = request.FILES.get("image")
        if image and (image.content_type not in ("image/jpeg", "image/png", "image/webp") or image.size > MAX_IMAGE_BYTES):
            return render(request, "wardrobe/closet.html", {"items": ClothingItem.objects.all(), "error": "Use a JPEG, PNG, or WebP image under 8 MB."})
        item = ClothingItem(name=name, category=category, color=request.POST.get("color", "unknown").strip() or "unknown",
                            style=request.POST.get("style", "").strip(), occasion=request.POST.get("occasion", "").strip())
        if image: item.image = image
        item.save()
        from django.shortcuts import redirect
        return redirect("wardrobe_page")
    return render(request, "wardrobe/closet.html", {"items": ClothingItem.objects.all().order_by("-created_at"), "categories": sorted(CATEGORIES)})
