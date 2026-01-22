from aiohttp import web
from datetime import datetime, timezone

from db.repository import LicenseRepository
from utils.validators import validate_hwid, normalize_hwid
from .middleware import get_client_ip

repo = LicenseRepository()


async def health_handler(request: web.Request) -> web.Response:
    """Health check endpoint."""
    return web.json_response(
        {
            "status": "ok",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )


async def verify_handler(request: web.Request) -> web.Response:
    """
    Verify license endpoint.

    POST /api/verify
    Body: { "telegram_id": int, "hwid": str }

    Returns:
    - 200: { "valid": true, "license_type": str, "max_profiles": int, "expires_at": str, "days_left": int, "message": "OK" }
    - 403: { "valid": false, "message": str }
    - 404: { "valid": false, "message": "License not found" }
    """
    try:
        data = await request.json()
    except Exception:
        return web.json_response(
            {"valid": False, "message": "Invalid JSON body"},
            status=400,
        )

    telegram_id = data.get("telegram_id")
    hwid = data.get("hwid")

    # Validate input
    if not telegram_id or not isinstance(telegram_id, int):
        return web.json_response(
            {"valid": False, "message": "Invalid telegram_id"},
            status=400,
        )

    if not hwid or not validate_hwid(hwid):
        return web.json_response(
            {"valid": False, "message": "Invalid hwid format"},
            status=400,
        )

    hwid = normalize_hwid(hwid)

    # Get license
    license = await repo.get_by_telegram_id(telegram_id)

    if not license:
        return web.json_response(
            {"valid": False, "message": "License not found"},
            status=404,
        )

    # Check if active
    if not license.is_active:
        return web.json_response(
            {"valid": False, "message": "License revoked"},
            status=403,
        )

    # Check if expired
    if license.is_expired:
        return web.json_response(
            {"valid": False, "message": "License expired"},
            status=403,
        )

    # Check HWID
    if license.hwid:
        if license.hwid != hwid:
            return web.json_response(
                {"valid": False, "message": "HWID mismatch"},
                status=403,
            )
    else:
        # First time - bind HWID
        await repo.update_hwid(license.license_key, hwid)

    # Update last seen and increment launches
    await repo.update_last_seen(license.license_key)

    # Log activity
    client_ip = get_client_ip(request)
    await repo.log_activity(
        license.license_key,
        telegram_id,
        "verify",
        hwid=hwid,
        ip_address=client_ip,
    )

    return web.json_response(
        {
            "valid": True,
            "license_type": license.license_type,
            "max_profiles": license.max_profiles,
            "expires_at": license.expires_at,
            "days_left": license.days_left,
            "message": "OK",
        }
    )


async def heartbeat_handler(request: web.Request) -> web.Response:
    """
    Heartbeat endpoint.

    POST /api/heartbeat
    Body: { "telegram_id": int, "hwid": str }

    Returns:
    - 200: { "ok": true }
    - 403: { "ok": false, "message": str }
    """
    try:
        data = await request.json()
    except Exception:
        return web.json_response(
            {"ok": False, "message": "Invalid JSON body"},
            status=400,
        )

    telegram_id = data.get("telegram_id")
    hwid = data.get("hwid")

    if not telegram_id or not isinstance(telegram_id, int):
        return web.json_response(
            {"ok": False, "message": "Invalid telegram_id"},
            status=400,
        )

    if hwid:
        hwid = normalize_hwid(hwid)

    # Get license
    license = await repo.get_by_telegram_id(telegram_id)

    if not license:
        return web.json_response(
            {"ok": False, "message": "License not found"},
            status=404,
        )

    if not license.is_active:
        return web.json_response(
            {"ok": False, "message": "License revoked"},
            status=403,
        )

    if license.is_expired:
        return web.json_response(
            {"ok": False, "message": "License expired"},
            status=403,
        )

    # Check HWID if provided
    if hwid and license.hwid and license.hwid != hwid:
        return web.json_response(
            {"ok": False, "message": "HWID mismatch"},
            status=403,
        )

    # Update last seen (without incrementing launches for heartbeat)
    await repo.update_last_seen(license.license_key)

    # Log activity
    client_ip = get_client_ip(request)
    await repo.log_activity(
        license.license_key,
        telegram_id,
        "heartbeat",
        hwid=hwid,
        ip_address=client_ip,
    )

    return web.json_response({"ok": True})


def setup_routes(app: web.Application):
    """Setup API routes."""
    app.router.add_get("/health", health_handler)
    app.router.add_get("/api/health", health_handler)
    app.router.add_post("/api/verify", verify_handler)
    app.router.add_post("/api/heartbeat", heartbeat_handler)
