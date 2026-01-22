import asyncio
import logging
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from config import config
from db.migrations import init_database
from bot.handlers import user_router, admin_router
from api.routes import setup_routes
from api.middleware import RateLimiter, rate_limit_middleware, error_middleware

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def on_startup(app: web.Application):
    """Called on application startup."""
    logger.info("Starting application...")

    # Initialize database
    await init_database()

    # Start bot polling in background
    bot = app["bot"]
    dp = app["dispatcher"]

    # Start polling in a separate task
    asyncio.create_task(dp.start_polling(bot))
    logger.info("Bot polling started")


async def on_shutdown(app: web.Application):
    """Called on application shutdown."""
    logger.info("Shutting down...")

    # Stop bot
    dp = app["dispatcher"]
    await dp.stop_polling()

    bot = app["bot"]
    await bot.session.close()

    logger.info("Shutdown complete")


def create_app() -> web.Application:
    """Create and configure the application."""
    # Create bot and dispatcher
    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    # Register routers
    dp.include_router(user_router)
    dp.include_router(admin_router)

    # Create web application
    app = web.Application(
        middlewares=[error_middleware, rate_limit_middleware]
    )

    # Store bot and dispatcher in app
    app["bot"] = bot
    app["dispatcher"] = dp
    app["rate_limiter"] = RateLimiter()

    # Setup routes
    setup_routes(app)

    # Setup lifecycle hooks
    app.on_startup.append(on_startup)
    app.on_shutdown.append(on_shutdown)

    return app


def main():
    """Main entry point."""
    if not config.BOT_TOKEN:
        logger.error("BOT_TOKEN is not set!")
        return

    if not config.ADMIN_IDS:
        logger.warning("ADMIN_IDS is not set. Admin commands will be disabled.")

    app = create_app()

    logger.info(f"Starting server on {config.API_HOST}:{config.API_PORT}")
    web.run_app(app, host=config.API_HOST, port=config.API_PORT)


if __name__ == "__main__":
    main()
