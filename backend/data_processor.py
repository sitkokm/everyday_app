"""
Data processing and parsing utilities.
Handles conversion between different data formats.
"""

import pandas as pd


def to_str_checkbox(list_val):
    """Convert list to comma-separated string."""
    if isinstance(list_val, list):
        return ", ".join(str(x) for x in list_val)
    return str(list_val) if list_val else ""


def parse_checkbox(cell_val):
    """Parse comma-separated string into list."""
    if isinstance(cell_val, list):
        return cell_val
    if not cell_val:
        return []
    return [x.strip() for x in str(cell_val).split(",") if x.strip()]


def parse_list(cell_val):
    """
    Parse a list stored as string using a special delimiter.
    Uses ||| delimiter to handle commas in text content.
    """
    if isinstance(cell_val, list):
        return cell_val
    if not cell_val:
        return []
    # Use a special delimiter that's unlikely to appear in text
    if "|||" in str(cell_val):
        return [x.strip() for x in str(cell_val).split("|||") if x.strip()]
    # Fallback to comma if old format
    return [x.strip() for x in str(cell_val).split(",") if x.strip()]


def to_str_list(list_val):
    """Convert list to string using special delimiter."""
    if isinstance(list_val, list):
        return "|||".join(str(x) for x in list_val)
    return str(list_val) if list_val else ""


def parse_emotions_with_scores(cell_val):
    """
    Parse emotions with optional scores.
    Format: 'Emotion1:score1, Emotion2:score2' or 'Emotion1, Emotion2'
    
    Returns:
        dict: {emotion: score} where score can be None
    """
    if isinstance(cell_val, dict):
        return cell_val
    if not cell_val:
        return {}
    result = {}
    emotions = parse_checkbox(cell_val)
    for emo_str in emotions:
        if ":" in emo_str:
            parts = emo_str.split(":", 1)
            emotion = parts[0].strip()
            try:
                score = int(float(parts[1].strip()))
            except (ValueError, TypeError):
                score = None
            result[emotion] = score
        else:
            result[emo_str.strip()] = None
    return result


def to_str_emotions_with_scores(emotions_dict):
    """Convert emotions dict to string format."""
    if isinstance(emotions_dict, dict):
        result = []
        for emotion, score in emotions_dict.items():
            if score is not None:
                result.append(f"{emotion}:{score}")
            else:
                result.append(emotion)
        return ", ".join(result)
    return ""


def key_for_entry(date_val):
    """Generate a key for an entry based on date."""
    if isinstance(date_val, str):
        return date_val[:10]
    return date_val.strftime('%Y-%m-%d')

