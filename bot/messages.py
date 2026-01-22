class Messages:
    """Bot message templates."""

    # ==================== User Messages ====================

    START = """
<b>Ad Clicker Premium</b>

Licensing bot for Ad Clicker Premium application.

<b>Your Telegram ID:</b> <code>{telegram_id}</code>
(Copy this to config.json if needed)

<b>Commands:</b>
/activate KEY - Activate your license
/status - Check license status
/help - Show help

<b>To purchase a license, contact the administrator.</b>
"""

    HELP = """
<b>Help</b>

<b>Available commands:</b>

/activate XXXX-XXXX-XXXX-XXXX
Activate your license key.

/status
View your current license status.

/help
Show this help message.

<b>Need support?</b>
Contact the administrator.
"""

    # Activation messages
    ACTIVATE_NO_KEY = "Please provide a license key.\n\nUsage: /activate XXXX-XXXX-XXXX-XXXX"

    ACTIVATE_INVALID_FORMAT = "Invalid key format.\n\nExpected format: XXXX-XXXX-XXXX-XXXX"

    ACTIVATE_NOT_FOUND = "License key not found.\n\nPlease check the key and try again."

    ACTIVATE_REVOKED = "This license has been revoked.\n\nContact administrator for support."

    ACTIVATE_EXPIRED = "This license has expired.\n\nContact administrator to renew."

    ACTIVATE_ALREADY_USED = "This key is already activated by another user."

    ACTIVATE_ALREADY_YOURS = "This key is already activated on your account."

    ACTIVATE_SUCCESS = """
<b>License activated successfully!</b>

<b>Type:</b> {license_type}
<b>Expires:</b> {expires_at}
<b>Max profiles:</b> {max_profiles}

<b>Your Telegram ID:</b> <code>{telegram_id}</code>

Enter this ID in the application settings.
"""

    # Status messages
    STATUS_NOT_FOUND = "No active license found for your account.\n\nUse /activate to activate a license."

    STATUS_INFO = """
<b>License Status</b>

<b>Type:</b> {license_type}
<b>Status:</b> {status}
<b>Expires:</b> {expires_at} ({days_left} days left)

<b>Max profiles:</b> {max_profiles}
<b>Last launch:</b> {last_seen}
<b>Total launches:</b> {total_launches}

<b>HWID:</b> <code>{hwid}</code>
<b>HWID resets left:</b> {hwid_resets}
"""

    # ==================== Admin Messages ====================

    ADMIN_NOT_AUTHORIZED = "You are not authorized to use this command."

    # Generate
    GENERATE_USAGE = """
<b>Usage:</b> /generate TYPE DAYS [EMAIL]

<b>Types:</b>
- trial (2 profiles)
- basic (5 profiles)
- pro (20 profiles)
- enterprise (unlimited)

<b>Example:</b>
/generate pro 30
/generate pro 30 user@example.com
"""

    GENERATE_INVALID_TYPE = "Invalid license type.\n\nAllowed: trial, basic, pro, enterprise"

    GENERATE_INVALID_DAYS = "Invalid number of days.\n\nMust be a positive number."

    GENERATE_SUCCESS = """
<b>License created!</b>

<b>Key:</b> <code>{license_key}</code>
<b>Type:</b> {license_type}
<b>Max profiles:</b> {max_profiles}
<b>Valid for:</b> {days} days
<b>Email:</b> {email}
"""

    # Revoke
    REVOKE_USAGE = "Usage: /revoke XXXX-XXXX-XXXX-XXXX"

    REVOKE_NOT_FOUND = "License not found."

    REVOKE_SUCCESS = "License <code>{license_key}</code> has been revoked."

    # List
    LIST_EMPTY = "No licenses found."

    LIST_HEADER = "<b>Licenses ({filter_type}):</b>\n\n"

    LIST_ITEM = """
<code>{license_key}</code>
Type: {license_type} | Profiles: {max_profiles}
Status: {status}
Expires: {expires_at}
---
"""

    # Info
    INFO_USAGE = "Usage: /info XXXX-XXXX-XXXX-XXXX"

    INFO_NOT_FOUND = "License not found."

    INFO_DETAILS = """
<b>License Details</b>

<b>Key:</b> <code>{license_key}</code>
<b>Type:</b> {license_type}
<b>Status:</b> {status}
<b>Max profiles:</b> {max_profiles}

<b>Telegram ID:</b> {telegram_id}
<b>HWID:</b> <code>{hwid}</code>
<b>Email:</b> {email}

<b>Created:</b> {created_at}
<b>Activated:</b> {activated_at}
<b>Expires:</b> {expires_at}

<b>Last seen:</b> {last_seen}
<b>Total launches:</b> {total_launches}
<b>HWID resets left:</b> {hwid_resets}
"""

    # Reset HWID
    RESET_HWID_USAGE = "Usage: /reset_hwid XXXX-XXXX-XXXX-XXXX"

    RESET_HWID_NOT_FOUND = "License not found."

    RESET_HWID_SUCCESS = "HWID reset for license <code>{license_key}</code>."

    # Stats
    STATS = """
<b>License Statistics</b>

<b>Total licenses:</b> {total}
<b>Active:</b> {active}
<b>Expired:</b> {expired}
<b>Revoked:</b> {revoked}

<b>Launches today:</b> {launches_today}
<b>Total launches:</b> {total_launches}
"""
