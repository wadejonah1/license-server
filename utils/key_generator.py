import secrets

# Alphabet without similar-looking characters (0/O, 1/I/L)
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def generate_license_key() -> str:
    """
    Generate a unique license key in format XXXX-XXXX-XXXX-XXXX.

    Uses a 32-character alphabet excluding similar characters.
    Total combinations: 32^16 = 1.2 x 10^24 (impossible to brute force).
    """
    segments = []
    for _ in range(4):
        segment = "".join(secrets.choice(ALPHABET) for _ in range(4))
        segments.append(segment)
    return "-".join(segments)


def generate_batch(count: int) -> list[str]:
    """Generate multiple unique license keys."""
    keys = set()
    while len(keys) < count:
        keys.add(generate_license_key())
    return list(keys)
