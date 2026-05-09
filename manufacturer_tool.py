"""
utils/manufacturer_tool.py
--------------------------
Utility helpers for manufacturer operations:
- generating authentication codes
- validating registration payloads
- sending confirmation emails (stub)
"""

import uuid
import re
import hashlib
import string
import secrets
from datetime import datetime


# ---------------------------------------------------------------------------
# Code generation
# ---------------------------------------------------------------------------

def generate_auth_code(prefix: str = "KAP") -> str:
    """
    Generate a unique product authentication code.
    Format: KAP-XXXXXXXX  (8 random uppercase alphanumeric chars)
    """
    alphabet = string.ascii_uppercase + string.digits
    random_part = "".join(secrets.choice(alphabet) for _ in range(8))
    return f"{prefix}-{random_part}"


def generate_manufacturer_id() -> str:
    """Return a new UUID4 string for a manufacturer record."""
    return str(uuid.uuid4())


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")
PHONE_REGEX = re.compile(r"^\+?[0-9\s\-()]{7,20}$")


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email.strip()))


def is_valid_phone(phone: str) -> bool:
    return bool(PHONE_REGEX.match(phone.strip()))


def validate_registration_payload(data: dict) -> list[str]:
    """
    Validate a manufacturer registration payload.
    Returns a list of error messages (empty list = valid).
    """
    errors: list[str] = []
    required_fields = ["name", "email", "phone", "business_name", "address", "password"]

    for field in required_fields:
        if not data.get(field, "").strip():
            errors.append(f"'{field}' is required.")

    if data.get("email") and not is_valid_email(data["email"]):
        errors.append("Invalid email address.")

    if data.get("phone") and not is_valid_phone(data["phone"]):
        errors.append("Invalid phone number.")

    if data.get("password") and len(data["password"]) < 8:
        errors.append("Password must be at least 8 characters.")

    return errors


def validate_product_payload(data: dict) -> list[str]:
    """
    Validate a product submission payload.
    Returns a list of error messages (empty list = valid).
    """
    errors: list[str] = []
    required_fields = ["name", "category", "description", "manufacturer_id"]

    for field in required_fields:
        if not data.get(field, "").strip():
            errors.append(f"'{field}' is required.")

    return errors


# ---------------------------------------------------------------------------
# Password hashing
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """Simple SHA-256 hash with a random salt (use bcrypt in production)."""
    salt = secrets.token_hex(16)
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}:{hashed}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against a stored salt:hash string."""
    try:
        salt, hashed = stored_hash.split(":", 1)
        return hashlib.sha256((salt + password).encode()).hexdigest() == hashed
    except ValueError:
        return False


# ---------------------------------------------------------------------------
# Misc
# ---------------------------------------------------------------------------

def sanitize_string(value: str, max_length: int = 255) -> str:
    """Strip and truncate a string to a safe maximum length."""
    return value.strip()[:max_length]


def current_utc_iso() -> str:
    """Return the current UTC timestamp as an ISO-8601 string."""
    return datetime.utcnow().isoformat() + "Z"
