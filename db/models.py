from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class License:
    id: Optional[int] = None
    license_key: str = ""
    telegram_id: Optional[int] = None
    hwid: Optional[str] = None
    email: Optional[str] = None
    license_type: str = "basic"
    max_profiles: int = 5
    expires_at: str = ""
    is_active: bool = True
    hwid_resets: int = 2
    created_at: str = ""
    activated_at: Optional[str] = None
    last_seen: Optional[str] = None
    total_launches: int = 0

    @property
    def is_expired(self) -> bool:
        if not self.expires_at:
            return False
        try:
            exp_date = datetime.fromisoformat(self.expires_at.replace("Z", "+00:00"))
            return datetime.now(exp_date.tzinfo) > exp_date
        except:
            return False

    @property
    def days_left(self) -> int:
        if not self.expires_at:
            return 0
        try:
            exp_date = datetime.fromisoformat(self.expires_at.replace("Z", "+00:00"))
            delta = exp_date - datetime.now(exp_date.tzinfo)
            return max(0, delta.days)
        except:
            return 0


@dataclass
class ActivityLog:
    id: Optional[int] = None
    license_key: str = ""
    telegram_id: Optional[int] = None
    action: str = ""
    hwid: Optional[str] = None
    ip_address: Optional[str] = None
    timestamp: str = ""
