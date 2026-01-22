import re

# Alphabet used in license keys
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"

# License key pattern: XXXX-XXXX-XXXX-XXXX
LICENSE_KEY_PATTERN = re.compile(
    f"^[{ALPHABET}]{{4}}-[{ALPHABET}]{{4}}-[{ALPHABET}]{{4}}-[{ALPHABET}]{{4}}$"
)

# HWID pattern: 16 hex characters
HWID_PATTERN = re.compile(r"^[a-fA-F0-9]{16}$")


def validate_license_key(key: str) -> bool:
    """
    Validate license key format.

    Expected format: XXXX-XXXX-XXXX-XXXX
    Where X is from the allowed alphabet.
    """
    if not key:
        return False
    key = key.upper().strip()
    return bool(LICENSE_KEY_PATTERN.match(key))


def validate_hwid(hwid: str) -> bool:
    """
    Validate HWID format.

    Expected format: 16 hexadecimal characters.
    """
    if not hwid:
        return False
    hwid = hwid.lower().strip()
    return bool(HWID_PATTERN.match(hwid))


def normalize_license_key(key: str) -> str:
    """Normalize license key to uppercase."""
    return key.upper().strip()


def normalize_hwid(hwid: str) -> str:
    """Normalize HWID to lowercase."""
    return hwid.lower().strip()
