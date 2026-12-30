"""Rank wardrobe combinations using color, style and occasion."""
from itertools import product

CATEGORIES = {"top", "bottom", "dress", "shoes", "outerwear", "accessory"}
NEUTRALS = {"black", "white", "gray", "grey", "beige", "brown", "navy", "cream"}
HUES = {"red": 0, "orange": 30, "yellow": 60, "green": 120, "blue": 220,
        "purple": 275, "pink": 330}


def color_score(a, b):
    a, b = (a or "unknown").lower(), (b or "unknown").lower()
    if "unknown" in (a, b):
        return 65
    if a == b:
        return 100
    if a in NEUTRALS or b in NEUTRALS:
        return 90
    if a in HUES and b in HUES:
        distance = abs(HUES[a] - HUES[b])
        distance = min(distance, 360 - distance)
        return 90 if distance <= 45 or distance >= 150 else 65
    return 65


def style_score(a, b):
    a, b = (a or "").lower().strip(), (b or "").lower().strip()
    if not a or not b:
        return 65
    if a == b:
        return 100
    groups = [{"casual", "cool", "streetwear", "relaxed"},
              {"elegant", "business", "formal", "classic"},
              {"cute", "vintage", "romantic"}]
    return 85 if any(a in group and b in group for group in groups) else 60


def recommend(items, occasion=None, limit=5, anchor_id=None, mood=None, outerwear=None):
    """Return up to limit outfits. An anchor must be included in every result."""
    items = [i for i in items if i.get("category") in CATEGORIES]
    if anchor_id is not None and not any(str(i["id"]) == str(anchor_id) for i in items):
        return []
    by_category = {c: [i for i in items if i["category"] == c] for c in CATEGORIES}
    bases = list(product(by_category["top"], by_category["bottom"]))
    bases += [(i,) for i in by_category["dress"]]
    jackets = by_category["outerwear"] if outerwear == "yes" else [] if outerwear == "no" else by_category["outerwear"]
    if anchor_id is not None and any(str(i["id"]) == str(anchor_id) for i in by_category["outerwear"]):
        jackets = by_category["outerwear"]
    accessories = by_category["accessory"] if anchor_id is not None and any(
        str(i["id"]) == str(anchor_id) for i in by_category["accessory"]) else []
    candidates = []
    for base, shoe, jacket, accessory in product(bases, by_category["shoes"] or [None],
                                                  jackets or [None], accessories or [None]):
        outfit = list(base) + [i for i in (shoe, jacket, accessory) if i]
        if anchor_id is not None and not any(str(i["id"]) == str(anchor_id) for i in outfit):
            continue
        from itertools import combinations
        pairs = list(combinations(outfit, 2))
        color = sum(color_score(a.get("color"), b.get("color")) for a,b in pairs) / max(1,len(pairs))
        style = sum(style_score(a.get("style"), b.get("style")) for a,b in pairs) / max(1,len(pairs))
        visual_pairs = [(a,b) for a,b in pairs if a.get("visual_cues") and b.get("visual_cues")]
        if visual_pairs:
            visual = sum(90 if ("simple" in a["visual_cues"]) == ("simple" in b["visual_cues"]) else 65
                         for a,b in visual_pairs) / len(visual_pairs)
            style = .8 * style + .2 * visual
        if mood:
            style = .7 * style + .3 * sum(style_score(i.get("style"), mood) for i in outfit) / len(outfit)
        occasion_score = sum(100 if (i.get("occasion") or "").lower() == occasion.lower() else
                             65 if not i.get("occasion") else 50 for i in outfit) / len(outfit) if occasion else 75
        rating = max(1, min(100, round(.5*color + .35*style + .15*occasion_score)))
        visual_scores = [i["visual_similarity"] for i in outfit
                         if str(i.get("id")) != str(anchor_id) and i.get("visual_similarity") is not None]
        if visual_scores:
            visual = round(sum(visual_scores) / len(visual_scores))
            rating = round(.8 * rating + .2 * visual)
        candidates.append({"items": outfit, "score": rating, "breakdown": {
            "color": round(color), "style": round(style), "occasion": round(occasion_score),
            "visual": round(sum(visual_scores)/len(visual_scores)) if visual_scores else None}})
    candidates.sort(key=lambda x: (-x["score"], tuple(str(i["id"]) for i in x["items"])))
    return candidates[:max(1, min(20, limit))]
