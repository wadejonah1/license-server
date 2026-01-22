import aiosqlite
from config import config


async def init_database():
    """Initialize database tables."""
    async with aiosqlite.connect(config.DATABASE_PATH) as db:
        # Licenses table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS licenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                license_key TEXT UNIQUE NOT NULL,
                telegram_id INTEGER,
                hwid TEXT,
                email TEXT,
                license_type TEXT DEFAULT 'basic',
                max_profiles INTEGER DEFAULT 5,
                expires_at TEXT,
                is_active INTEGER DEFAULT 1,
                hwid_resets INTEGER DEFAULT 2,
                created_at TEXT,
                activated_at TEXT,
                last_seen TEXT,
                total_launches INTEGER DEFAULT 0
            )
        """)

        # Activity log table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                license_key TEXT,
                telegram_id INTEGER,
                action TEXT,
                hwid TEXT,
                ip_address TEXT,
                timestamp TEXT
            )
        """)

        # Admin users table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS admin_users (
                telegram_id INTEGER PRIMARY KEY,
                added_at TEXT
            )
        """)

        # Create indexes
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_licenses_telegram_id ON licenses(telegram_id)"
        )
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_licenses_key ON licenses(license_key)"
        )
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_activity_timestamp ON activity_log(timestamp)"
        )

        await db.commit()
        print("Database initialized successfully")
