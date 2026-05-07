import json

def parse_aad(raw_text):
    """
    Parse AAD from any structured format
    Supports: JSON, comma, pipe, semicolon, newline separated
    """
    raw_text = raw_text.strip()
    
    if not raw_text:
        return {"ok": False, "error": "AAD is empty."}
    
    # Try JSON first
    try:
        parsed = json.loads(raw_text)
        if isinstance(parsed, dict):
            return {"ok": True, "data": parsed, "warnings": []}
    except json.JSONDecodeError:
        pass
    
    # Detect separator
    separators = {",": 0, "|": 0, ";": 0, "\n": 0}
    for char in raw_text:
        if char in separators:
            separators[char] += 1
    
    # Pick most frequent separator
    separator = max(separators, key=separators.get)
    
    # Split into chunks
    chunks = [c.strip() for c in raw_text.split(separator) if c.strip()]
    
    result = {}
    warnings = []
    
    for chunk in chunks:
        # Find = or : as key-value splitter
        eq_idx = chunk.find("=")
        co_idx = chunk.find(":")
        
        if eq_idx > -1 and co_idx > -1:
            split_idx = min(eq_idx, co_idx)
        elif eq_idx > -1:
            split_idx = eq_idx
        elif co_idx > -1:
            split_idx = co_idx
        else:
            warnings.append(f"⚠ Skipped: '{chunk}' — no key=value format found")
            continue
        
        key   = chunk[:split_idx].strip()
        value = chunk[split_idx + 1:].strip()
        
        if not key:
            warnings.append(f"⚠ Skipped: '{chunk}' — empty key")
            continue
        
        if key in result:
            warnings.append(f"⚠ Duplicate key '{key}' — keeping latest value")
        
        result[key] = value
    
    if not result:
        return {
            "ok": False,
            "error": "Could not extract any key-value pairs. Please check format."
        }
    
    return {"ok": True, "data": result, "warnings": warnings}


def group_by_country(entries, query):
    """
    Group search results by country
    with frequency count
    """
    grouped = {}
    
    for entry in entries:
        country = entry.get("country", "Unknown")
        
        if country not in grouped:
            grouped[country] = {
                "count": 0,
                "entries": []
            }
        
        grouped[country]["count"] += 1
        grouped[country]["entries"].append(entry.get("aad", {}))
    
    # Sort by frequency — highest first
    sorted_grouped = dict(
        sorted(grouped.items(), key=lambda x: x[1]["count"], reverse=True)
    )
    
    return sorted_grouped