
import re
import json
from datetime import datetime, timezone
from typing import Any, Optional


# Get current UTC date and time
def get_current_datetime() -> datetime:
    return datetime.now(timezone.utc)


# Generate a readable timestamp
def get_formatted_datetime(
    date_time: Optional[datetime] = None
) -> str:

    if date_time is None:
        date_time = get_current_datetime()

    return date_time.strftime("%Y-%m-%d %H:%M:%S")


# Clean and normalize text
def clean_text(text: str) -> str:

    if not isinstance(text, str):
        return ""

    text = text.strip()
    text = re.sub(r"\s+", " ", text)

    return text


# Convert text into lowercase normalized text
def normalize_text(text: str) -> str:

    return clean_text(text).lower()


# Convert list of strings into unique list
def remove_duplicates(items: list[str]) -> list[str]:

    unique_items = []
    seen = set()

    for item in items:

        cleaned_item = clean_text(item)

        if cleaned_item and cleaned_item.lower() not in seen:
            unique_items.append(cleaned_item)
            seen.add(cleaned_item.lower())

    return unique_items


# Convert dictionary into JSON string
def convert_to_json(data: Any) -> str:

    return json.dumps(
        data,
        ensure_ascii=False,
        indent=4,
        default=str
    )


# Safely convert JSON string into Python data
def parse_json(json_data: str) -> Optional[Any]:

    try:
        return json.loads(json_data)

    except (json.JSONDecodeError, TypeError):
        return None


# Calculate percentage
def calculate_percentage(
    obtained: float,
    total: float
) -> float:

    if total <= 0:
        return 0.0

    percentage = (obtained / total) * 100

    return round(percentage, 2)


# Truncate long text
def truncate_text(
    text: str,
    max_length: int = 500
) -> str:

    text = clean_text(text)

    if max_length < 0:
        raise ValueError("max_length cannot be negative.")

    if len(text) <= max_length:
        return text

    if max_length <= 3:
        return "." * max_length

    return text[:max_length - 3] + "..."


# Extract words from text
def extract_words(text: str) -> list[str]:

    text = normalize_text(text)

    return re.findall(r"\b[\w+#.]+\b", text)


# Create a standard API response
def create_response(
    success: bool,
    message: str,
    data: Optional[Any] = None
) -> dict:

    return {
        "success": success,
        "message": message,
        "data": data
    }


# Validate whether a value is empty
def is_empty(value: Any) -> bool:

    if value is None:
        return True

    if isinstance(value, str):
        return not value.strip()

    if isinstance(value, (list, tuple, set, dict)):
        return len(value) == 0

    return False
