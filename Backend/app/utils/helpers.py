import random
import string

def generate_booking_reference() -> str:
    """
    Generate a unique 6-character alphanumeric booking reference (PNR).
    Example: AB97X2
    """
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choices(chars, k=6))
