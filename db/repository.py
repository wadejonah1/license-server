import aiosqlite
from datetime import datetime, timezone
from typing import Optional
from .models import License, ActivityLog
from config import config


class LicenseRepository:
    def __init__(self):
        self.db_path = config.DATABASE_PATH

    # ==================== License CRUD ====================

    async def create_license(self, license: License) -> License:
        """Create a new license."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO licenses
                (license_key, email, license_type, max_profiles, expires_at,
                 is_active, hwid_resets, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    license.license_key,
                    license.email,
                    license.license_type,
                    license.max_profiles,
                    license.expires_at,
                    1 if license.is_active else 0,
                    license.hwid_resets,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
            await db.commit()
            license.id = cursor.lastrowid
            return license

    async def get_by_key(self, license_key: str) -> Optional[License]:
        """Get license by key."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM licenses WHERE license_key = ?", (license_key,)
            )
            row = await cursor.fetchone()
            if row:
                return self._row_to_license(row)
            return None

    async def get_by_telegram_id(self, telegram_id: int) -> Optional[License]:
        """Get license by Telegram ID."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM licenses WHERE telegram_id = ?", (telegram_id,)
            )
            row = await cursor.fetchone()
            if row:
                return self._row_to_license(row)
            return None

    async def activate_license(
        self, license_key: str, telegram_id: int
    ) -> Optional[License]:
        """Activate a license for a Telegram user."""
        async with aiosqlite.connect(self.db_path) as db:
            now = datetime.now(timezone.utc).isoformat()
            await db.execute(
                """
                UPDATE licenses
                SET telegram_id = ?, activated_at = ?
                WHERE license_key = ?
                """,
                (telegram_id, now, license_key),
            )
            await db.commit()
        return await self.get_by_key(license_key)

    async def update_hwid(self, license_key: str, hwid: str) -> None:
        """Update HWID for a license."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE licenses SET hwid = ? WHERE license_key = ?",
                (hwid, license_key),
            )
            await db.commit()

    async def update_last_seen(self, license_key: str) -> None:
        """Update last seen timestamp and increment launches."""
        async with aiosqlite.connect(self.db_path) as db:
            now = datetime.now(timezone.utc).isoformat()
            await db.execute(
                """
                UPDATE licenses
                SET last_seen = ?, total_launches = total_launches + 1
                WHERE license_key = ?
                """,
                (now, license_key),
            )
            await db.commit()

    async def revoke_license(self, license_key: str) -> bool:
        """Revoke a license."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "UPDATE licenses SET is_active = 0 WHERE license_key = ?",
                (license_key,),
            )
            await db.commit()
            return cursor.rowcount > 0

    async def reset_hwid(self, license_key: str, decrement_user_resets: bool = False) -> bool:
        """Reset HWID for a license."""
        async with aiosqlite.connect(self.db_path) as db:
            if decrement_user_resets:
                await db.execute(
                    """
                    UPDATE licenses
                    SET hwid = NULL, hwid_resets = hwid_resets - 1
                    WHERE license_key = ? AND hwid_resets > 0
                    """,
                    (license_key,),
                )
            else:
                await db.execute(
                    "UPDATE licenses SET hwid = NULL WHERE license_key = ?",
                    (license_key,),
                )
            await db.commit()
            return True

    async def get_all_licenses(
        self, filter_type: str = "all"
    ) -> list[License]:
        """Get all licenses with optional filter."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row

            if filter_type == "active":
                cursor = await db.execute(
                    "SELECT * FROM licenses WHERE is_active = 1 ORDER BY created_at DESC"
                )
            elif filter_type == "expired":
                cursor = await db.execute(
                    "SELECT * FROM licenses WHERE is_active = 1 AND expires_at < ? ORDER BY expires_at DESC",
                    (datetime.now(timezone.utc).isoformat(),),
                )
            else:
                cursor = await db.execute(
                    "SELECT * FROM licenses ORDER BY created_at DESC"
                )

            rows = await cursor.fetchall()
            return [self._row_to_license(row) for row in rows]

    async def get_stats(self) -> dict:
        """Get license statistics."""
        async with aiosqlite.connect(self.db_path) as db:
            stats = {}

            # Total licenses
            cursor = await db.execute("SELECT COUNT(*) FROM licenses")
            stats["total"] = (await cursor.fetchone())[0]

            # Active licenses
            cursor = await db.execute(
                "SELECT COUNT(*) FROM licenses WHERE is_active = 1"
            )
            stats["active"] = (await cursor.fetchone())[0]

            # Expired licenses
            now = datetime.now(timezone.utc).isoformat()
            cursor = await db.execute(
                "SELECT COUNT(*) FROM licenses WHERE is_active = 1 AND expires_at < ?",
                (now,),
            )
            stats["expired"] = (await cursor.fetchone())[0]

            # Revoked licenses
            cursor = await db.execute(
                "SELECT COUNT(*) FROM licenses WHERE is_active = 0"
            )
            stats["revoked"] = (await cursor.fetchone())[0]

            # Total launches today
            today = datetime.now(timezone.utc).date().isoformat()
            cursor = await db.execute(
                "SELECT COUNT(*) FROM activity_log WHERE action = 'verify' AND timestamp LIKE ?",
                (f"{today}%",),
            )
            stats["launches_today"] = (await cursor.fetchone())[0]

            # Total launches all time
            cursor = await db.execute("SELECT SUM(total_launches) FROM licenses")
            result = (await cursor.fetchone())[0]
            stats["total_launches"] = result if result else 0

            return stats

    def _row_to_license(self, row) -> License:
        """Convert database row to License object."""
        return License(
            id=row["id"],
            license_key=row["license_key"],
            telegram_id=row["telegram_id"],
            hwid=row["hwid"],
            email=row["email"],
            license_type=row["license_type"],
            max_profiles=row["max_profiles"],
            expires_at=row["expires_at"],
            is_active=bool(row["is_active"]),
            hwid_resets=row["hwid_resets"],
            created_at=row["created_at"],
            activated_at=row["activated_at"],
            last_seen=row["last_seen"],
            total_launches=row["total_launches"],
        )

    # ==================== Activity Log ====================

    async def log_activity(
        self,
        license_key: str,
        telegram_id: Optional[int],
        action: str,
        hwid: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> None:
        """Log an activity."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO activity_log
                (license_key, telegram_id, action, hwid, ip_address, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    license_key,
                    telegram_id,
                    action,
                    hwid,
                    ip_address,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
            await db.commit()
