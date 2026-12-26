
import re
from typing import Any
from urllib.parse import urlparse


# Validate email address
def validate_email(email: str) -> bool:

    if not isinstance(email, str):
        return False

    email = email.strip()

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.fullmatch(pattern, email))


# Validate password
def validate_password(password: str) -> bool:

    if not isinstance(password, str):
        return False

    if len(password) < 8 or len(password) > 128:
        return False

    has_uppercase = any(char.isupper() for char in password)
    has_lowercase = any(char.islower() for char in password)
    has_digit = any(char.isdigit() for char in password)

    return has_uppercase and has_lowercase and has_digit


# Validate phone number
def validate_phone_number(phone: str) -> bool:

    if not isinstance(phone, str):
        return False

    phone = phone.strip()

    pattern = r"^\+?[0-9]{10,15}$"

    return bool(re.fullmatch(pattern, phone))


# Validate URL
def validate_url(url: str) -> bool:

    if not isinstance(url, str):
        return False

    try:
        parsed_url = urlparse(url.strip())

        return (
            parsed_url.scheme in {"http", "https"}
            and bool(parsed_url.netloc)
            and " " not in url
        )

    except ValueError:
        return False


# Validate person's full name
def validate_name(name: str) -> bool:

    if not isinstance(name, str):
        return False

    name = name.strip()

    if len(name) < 2 or len(name) > 100:
        return False

    pattern = r"^[A-Za-z][A-Za-z .'-]*$"

    return bool(re.fullmatch(pattern, name))


# Validate skills list
def validate_skills(skills: list[str]) -> bool:

    if not isinstance(skills, list):
        return False

    if not skills:
        return False

    return all(
        isinstance(skill, str)
        and 0 < len(skill.strip()) <= 100
        for skill in skills
    )


# Validate target job role
def validate_target_role(role: str) -> bool:

    if not isinstance(role, str):
        return False

    role = role.strip()

    return 2 <= len(role) <= 150


# Validate application status
def validate_application_status(status: str) -> bool:

    allowed_statuses = {
        "Applied",
        "Shortlisted",
        "Interview Scheduled",
        "Selected",
        "Rejected"
    }

    return isinstance(status, str) and status in allowed_statuses


# Validate positive integer
def validate_positive_integer(value: Any) -> bool:

    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value > 0
    )


# Validate text length
def validate_text_length(
    text: str,
    min_length: int = 1,
    max_length: int = 1000
) -> bool:

    if not isinstance(text, str):
        return False

    if min_length < 0 or max_length < min_length:
        return False

    text = text.strip()

    return min_length <= len(text) <= max_length
