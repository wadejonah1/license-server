import time
from collections import defaultdict
from aiohttp import web
from config import config


class RateLimiter:
    """Simple in-memory rate limiter."""

    def __init__(self, max_requests: int = None, window_seconds: int = 60):
        self.max_requests = max_requests or config.MAX_REQUESTS_PER_MINUTE
        self.window_seconds = window_seconds
        self.requests: dict[str, list[float]] = defaultdict(list)

    def is_allowed(self, client_ip: str) -> bool:
        """Check if request is allowed for this IP."""
        now = time.time()
        window_start = now - self.window_seconds

        # Clean old requests
        self.requests[client_ip] = [
            t for t in self.requests[client_ip] if t > window_start
        ]

        # Check limit
        if len(self.requests[client_ip]) >= self.max_requests:
            return False

        # Record this request
        self.requests[client_ip].append(now)
        return True

    def get_remaining(self, client_ip: str) -> int:
        """Get remaining requests for this IP."""
        now = time.time()
        window_start = now - self.window_seconds

        current_requests = len(
            [t for t in self.requests[client_ip] if t > window_start]
        )
        return max(0, self.max_requests - current_requests)


def get_client_ip(request: web.Request) -> str:
    """Extract client IP from request."""
    # Check X-Forwarded-For header (for proxies/load balancers)
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()

    # Check X-Real-IP header
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip

    # Fall back to peername
    peername = request.transport.get_extra_info("peername")
    if peername:
        return peername[0]

    return "unknown"


@web.middleware
async def rate_limit_middleware(request: web.Request, handler):
    """Rate limiting middleware."""
    rate_limiter = request.app.get("rate_limiter")

    if rate_limiter:
        client_ip = get_client_ip(request)

        if not rate_limiter.is_allowed(client_ip):
            return web.json_response(
                {
                    "valid": False,
                    "ok": False,
                    "message": "Rate limit exceeded. Try again later.",
                },
                status=429,
            )

    return await handler(request)


@web.middleware
async def error_middleware(request: web.Request, handler):
    """Error handling middleware."""
    try:
        return await handler(request)
    except web.HTTPException:
        raise
    except Exception as e:
        print(f"API Error: {e}")
        return web.json_response(
            {
                "valid": False,
                "ok": False,
                "message": "Internal server error",
            },
            status=500,
        )
