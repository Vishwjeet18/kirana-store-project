SUGGESTION_MAP = {
    "rice": ["dal", "ghee", "spices"],
    "tea": ["sugar", "milk"],
    "bread": ["butter", "jam"],
    "noodles": ["sauce", "vegetables"],
    "soap": ["shampoo", "detergent"],
}


def get_ai_suggestions(items):
    suggestions = []
    item_names = [item["name"].lower() for item in items if item.get("name")]

    for key, related in SUGGESTION_MAP.items():
        if key in item_names:
            suggestions.extend(related)

    if not suggestions:
        suggestions = ["biscuits", "chocolates", "salt", "turmeric"]

    seen = set()
    unique = []
    for suggestion in suggestions:
        if suggestion not in seen:
            seen.add(suggestion)
            unique.append(suggestion)

    return unique[:5]
