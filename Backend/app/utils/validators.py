import re

def is_valid_email(email: str) -> bool:
    """
    Validate email address format.
    """
    email_regex = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(email_regex, email))

def is_valid_phone(phone: str) -> bool:
    """
    Validate phone number format. Matches standard formats including '+' prefix.
    """
    phone_regex = r"^\+?[0-9\s\-]{7,15}$"
    return bool(re.match(phone_regex, phone))
