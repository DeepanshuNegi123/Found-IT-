import re
from datetime import timedelta
from .models import Item


def extract_keywords(text):
    """Simple tokenizer stripping common stop words."""
    stop_words = {'the', 'a', 'an', 'and', 'or', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'my', 'is', 'was', 'it'}
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    return {w for w in words if w not in stop_words}


def find_match_suggestions(target_item, min_score=35):
    """
    Evaluates multi-attribute proximity matching between lost and found items.
    Scoring breakdown:
    - Same Category: +40 points
    - Same Campus Location: +25 points
    - Date Proximity (within 7 days): +15 points
    - Title/Description Keyword Overlap: up to +20 points
    Total possible: 100 points.
    """
    opposite_type = 'found' if target_item.item_type == 'lost' else 'lost'
    candidates = Item.objects.filter(item_type=opposite_type).exclude(status__in=['RESOLVED', 'DISPOSED'])

    target_keywords = extract_keywords(f"{target_item.title} {target_item.description}")
    suggestions = []

    for candidate in candidates:
        score = 0
        reasons = []

        # 1. Category Match (40 pts)
        if candidate.category_id == target_item.category_id:
            score += 40
            reasons.append(f"Matching category ({target_item.category.name})")

        # 2. Location Proximity (25 pts)
        if candidate.location_id == target_item.location_id:
            score += 25
            reasons.append(f"Same campus location ({target_item.location.name})")

        # 3. Time Window Proximity (15 pts)
        date_diff = abs((candidate.date_lost_or_found - target_item.date_lost_or_found).days)
        if date_diff <= 7:
            score += 15
            reasons.append(f"Reported within {date_diff} day(s)")

        # 4. Keyword Overlap (up to 20 pts)
        candidate_keywords = extract_keywords(f"{candidate.title} {candidate.description}")
        overlap = target_keywords.intersection(candidate_keywords)
        if overlap:
            text_score = min(20, len(overlap) * 7)
            score += text_score
            reasons.append(f"Shared keywords: {', '.join(list(overlap)[:3])}")

        if score >= min_score:
            confidence = 'High' if score >= 70 else 'Medium' if score >= 50 else 'Low'
            suggestions.append({
                'item': candidate,
                'score': min(score, 100),
                'confidence': confidence,
                'reasons': reasons,
            })

    # Sort suggestions by descending score
    suggestions.sort(key=lambda s: s['score'], reverse=True)
    return suggestions
