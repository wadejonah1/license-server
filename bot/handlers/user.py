from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandStart

from bot.messages import Messages
from bot.keyboards import Keyboards
from db.repository import LicenseRepository
from utils.validators import validate_license_key, normalize_license_key

router = Router()
repo = LicenseRepository()


@router.message(CommandStart())
async def cmd_start(message: Message):
    """Handle /start command."""
    telegram_id = message.from_user.id
    await message.answer(
        Messages.START.format(telegram_id=telegram_id),
        parse_mode="HTML"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Handle /help command."""
    await message.answer(Messages.HELP, parse_mode="HTML")


@router.message(Command("activate"))
async def cmd_activate(message: Message):
    """Handle /activate command."""
    args = message.text.split(maxsplit=1)

    if len(args) < 2:
        await message.answer(Messages.ACTIVATE_NO_KEY)
        return

    key = normalize_license_key(args[1])

    if not validate_license_key(key):
        await message.answer(Messages.ACTIVATE_INVALID_FORMAT)
        return

    # Get license from database
    license = await repo.get_by_key(key)

    if not license:
        await message.answer(Messages.ACTIVATE_NOT_FOUND)
        return

    if not license.is_active:
        await message.answer(Messages.ACTIVATE_REVOKED)
        return

    if license.is_expired:
        await message.answer(Messages.ACTIVATE_EXPIRED)
        return

    telegram_id = message.from_user.id

    # Check if already activated
    if license.telegram_id:
        if license.telegram_id == telegram_id:
            await message.answer(Messages.ACTIVATE_ALREADY_YOURS)
        else:
            await message.answer(Messages.ACTIVATE_ALREADY_USED)
        return

    # Activate license
    license = await repo.activate_license(key, telegram_id)

    # Log activity
    await repo.log_activity(key, telegram_id, "activate")

    # Format expiration date
    expires_formatted = license.expires_at[:10] if license.expires_at else "N/A"

    await message.answer(
        Messages.ACTIVATE_SUCCESS.format(
            license_type=license.license_type.upper(),
            expires_at=expires_formatted,
            max_profiles=license.max_profiles,
            telegram_id=telegram_id,
        ),
        parse_mode="HTML",
    )


@router.message(Command("status"))
async def cmd_status(message: Message):
    """Handle /status command."""
    telegram_id = message.from_user.id

    license = await repo.get_by_telegram_id(telegram_id)

    if not license:
        await message.answer(Messages.STATUS_NOT_FOUND)
        return

    # Determine status
    if not license.is_active:
        status = "REVOKED"
    elif license.is_expired:
        status = "EXPIRED"
    else:
        status = "ACTIVE"

    # Format dates
    expires_formatted = license.expires_at[:10] if license.expires_at else "N/A"
    last_seen_formatted = license.last_seen[:19].replace("T", " ") if license.last_seen else "Never"
    hwid_display = license.hwid if license.hwid else "Not bound"

    await message.answer(
        Messages.STATUS_INFO.format(
            license_type=license.license_type.upper(),
            status=status,
            expires_at=expires_formatted,
            days_left=license.days_left,
            max_profiles=license.max_profiles,
            last_seen=last_seen_formatted,
            total_launches=license.total_launches,
            hwid=hwid_display,
            hwid_resets=license.hwid_resets,
        ),
        parse_mode="HTML",
    )


# Callback handlers
@router.callback_query(F.data == "status")
async def callback_status(callback: CallbackQuery):
    """Handle status callback."""
    await callback.answer()
    # Create a fake message to reuse the command handler
    await cmd_status(callback.message)


@router.callback_query(F.data == "help")
async def callback_help(callback: CallbackQuery):
    """Handle help callback."""
    await callback.answer()
    await callback.message.answer(Messages.HELP, parse_mode="HTML")


@router.callback_query(F.data == "menu")
async def callback_menu(callback: CallbackQuery):
    """Handle menu callback."""
    await callback.answer()
    await callback.message.answer(Messages.START, parse_mode="HTML")
