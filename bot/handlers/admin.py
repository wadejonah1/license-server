from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from datetime import datetime, timezone, timedelta

from bot.messages import Messages
from db.repository import LicenseRepository
from db.models import License
from utils.key_generator import generate_license_key
from utils.validators import validate_license_key, normalize_license_key
from config import config

router = Router()
repo = LicenseRepository()


def is_admin(user_id: int) -> bool:
    """Check if user is admin."""
    return user_id in config.ADMIN_IDS


@router.message(Command("generate"))
async def cmd_generate(message: Message):
    """Handle /generate command (admin only)."""
    if not is_admin(message.from_user.id):
        await message.answer(Messages.ADMIN_NOT_AUTHORIZED)
        return

    args = message.text.split()

    if len(args) < 3:
        await message.answer(Messages.GENERATE_USAGE, parse_mode="HTML")
        return

    license_type = args[1].lower()
    days_str = args[2]
    email = args[3] if len(args) > 3 else None

    # Validate license type
    if license_type not in config.LICENSE_TYPES:
        await message.answer(Messages.GENERATE_INVALID_TYPE)
        return

    # Validate days
    try:
        days = int(days_str)
        if days <= 0:
            raise ValueError()
    except ValueError:
        await message.answer(Messages.GENERATE_INVALID_DAYS)
        return

    # Generate key
    license_key = generate_license_key()

    # Calculate expiration (from activation, but we set it now for display)
    expires_at = (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()

    # Get max profiles for this license type
    max_profiles = config.LICENSE_TYPES[license_type]["max_profiles"]

    # Create license
    license = License(
        license_key=license_key,
        license_type=license_type,
        max_profiles=max_profiles,
        expires_at=expires_at,
        email=email,
    )

    await repo.create_license(license)

    await message.answer(
        Messages.GENERATE_SUCCESS.format(
            license_key=license_key,
            license_type=license_type.upper(),
            max_profiles=max_profiles,
            days=days,
            email=email or "N/A",
        ),
        parse_mode="HTML",
    )


@router.message(Command("revoke"))
async def cmd_revoke(message: Message):
    """Handle /revoke command (admin only)."""
    if not is_admin(message.from_user.id):
        await message.answer(Messages.ADMIN_NOT_AUTHORIZED)
        return

    args = message.text.split()

    if len(args) < 2:
        await message.answer(Messages.REVOKE_USAGE)
        return

    key = normalize_license_key(args[1])

    if not validate_license_key(key):
        await message.answer(Messages.ACTIVATE_INVALID_FORMAT)
        return

    license = await repo.get_by_key(key)

    if not license:
        await message.answer(Messages.REVOKE_NOT_FOUND)
        return

    await repo.revoke_license(key)
    await repo.log_activity(key, message.from_user.id, "revoke")

    await message.answer(
        Messages.REVOKE_SUCCESS.format(license_key=key),
        parse_mode="HTML",
    )


@router.message(Command("list"))
async def cmd_list(message: Message):
    """Handle /list command (admin only)."""
    if not is_admin(message.from_user.id):
        await message.answer(Messages.ADMIN_NOT_AUTHORIZED)
        return

    args = message.text.split()
    filter_type = args[1].lower() if len(args) > 1 else "all"

    if filter_type not in ["all", "active", "expired"]:
        filter_type = "all"

    licenses = await repo.get_all_licenses(filter_type)

    if not licenses:
        await message.answer(Messages.LIST_EMPTY)
        return

    response = Messages.LIST_HEADER.format(filter_type=filter_type.upper())

    for lic in licenses[:20]:  # Limit to 20 items
        if not lic.is_active:
            status = "REVOKED"
        elif lic.is_expired:
            status = "EXPIRED"
        else:
            status = "ACTIVE"

        expires_formatted = lic.expires_at[:10] if lic.expires_at else "N/A"

        response += Messages.LIST_ITEM.format(
            license_key=lic.license_key,
            license_type=lic.license_type.upper(),
            max_profiles=lic.max_profiles,
            status=status,
            expires_at=expires_formatted,
        )

    if len(licenses) > 20:
        response += f"\n... and {len(licenses) - 20} more"

    await message.answer(response, parse_mode="HTML")


@router.message(Command("info"))
async def cmd_info(message: Message):
    """Handle /info command (admin only)."""
    if not is_admin(message.from_user.id):
        await message.answer(Messages.ADMIN_NOT_AUTHORIZED)
        return

    args = message.text.split()

    if len(args) < 2:
        await message.answer(Messages.INFO_USAGE)
        return

    key = normalize_license_key(args[1])

    if not validate_license_key(key):
        await message.answer(Messages.ACTIVATE_INVALID_FORMAT)
        return

    license = await repo.get_by_key(key)

    if not license:
        await message.answer(Messages.INFO_NOT_FOUND)
        return

    # Determine status
    if not license.is_active:
        status = "REVOKED"
    elif license.is_expired:
        status = "EXPIRED"
    else:
        status = "ACTIVE"

    # Format dates
    created_formatted = license.created_at[:19].replace("T", " ") if license.created_at else "N/A"
    activated_formatted = license.activated_at[:19].replace("T", " ") if license.activated_at else "Not activated"
    expires_formatted = license.expires_at[:10] if license.expires_at else "N/A"
    last_seen_formatted = license.last_seen[:19].replace("T", " ") if license.last_seen else "Never"

    await message.answer(
        Messages.INFO_DETAILS.format(
            license_key=license.license_key,
            license_type=license.license_type.upper(),
            status=status,
            max_profiles=license.max_profiles,
            telegram_id=license.telegram_id or "Not bound",
            hwid=license.hwid or "Not bound",
            email=license.email or "N/A",
            created_at=created_formatted,
            activated_at=activated_formatted,
            expires_at=expires_formatted,
            last_seen=last_seen_formatted,
            total_launches=license.total_launches,
            hwid_resets=license.hwid_resets,
        ),
        parse_mode="HTML",
    )


@router.message(Command("reset_hwid"))
async def cmd_reset_hwid(message: Message):
    """Handle /reset_hwid command (admin only)."""
    if not is_admin(message.from_user.id):
        await message.answer(Messages.ADMIN_NOT_AUTHORIZED)
        return

    args = message.text.split()

    if len(args) < 2:
        await message.answer(Messages.RESET_HWID_USAGE)
        return

    key = normalize_license_key(args[1])

    if not validate_license_key(key):
        await message.answer(Messages.ACTIVATE_INVALID_FORMAT)
        return

    license = await repo.get_by_key(key)

    if not license:
        await message.answer(Messages.RESET_HWID_NOT_FOUND)
        return

    await repo.reset_hwid(key, decrement_user_resets=False)
    await repo.log_activity(key, message.from_user.id, "reset_hwid")

    await message.answer(
        Messages.RESET_HWID_SUCCESS.format(license_key=key),
        parse_mode="HTML",
    )


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    """Handle /stats command (admin only)."""
    if not is_admin(message.from_user.id):
        await message.answer(Messages.ADMIN_NOT_AUTHORIZED)
        return

    stats = await repo.get_stats()

    await message.answer(
        Messages.STATS.format(
            total=stats["total"],
            active=stats["active"],
            expired=stats["expired"],
            revoked=stats["revoked"],
            launches_today=stats["launches_today"],
            total_launches=stats["total_launches"],
        ),
        parse_mode="HTML",
    )
