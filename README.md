# Ad Clicker License Server

Telegram bot + HTTP API for license management.

## Setup

### 1. Create Telegram Bot

1. Message @BotFather on Telegram
2. Send `/newbot` and follow instructions
3. Copy the bot token

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:
```
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=your_telegram_id
```

To get your Telegram ID, message @userinfobot

### 3. Run Locally

```bash
pip install -r requirements.txt
python main.py
```

### 4. Deploy to Railway

1. Push code to GitHub
2. Go to railway.app
3. New Project → Deploy from GitHub
4. Add environment variables
5. Add Volume mounted at `/data`

## Bot Commands

### User Commands
- `/start` - Welcome message
- `/activate KEY` - Activate license
- `/status` - Check license status
- `/help` - Help

### Admin Commands
- `/generate TYPE DAYS [EMAIL]` - Create license
- `/revoke KEY` - Revoke license
- `/list [active|expired|all]` - List licenses
- `/info KEY` - License details
- `/reset_hwid KEY` - Reset HWID
- `/stats` - Statistics

## API Endpoints

### POST /api/verify
```json
Request: { "telegram_id": 123, "hwid": "abc123..." }
Response: { "valid": true, "license_type": "pro", "max_profiles": 20, "expires_at": "...", "days_left": 30 }
```

### POST /api/heartbeat
```json
Request: { "telegram_id": 123, "hwid": "abc123..." }
Response: { "ok": true }
```

### GET /health
```json
Response: { "status": "ok", "timestamp": "..." }
```
