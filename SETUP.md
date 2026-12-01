# Setup Guide

## 1. Telegram credentials
- `API_ID` and `API_HASH`: obtain them from Telegram's developer tools.
- `BOT_TOKEN`: create a bot with BotFather.
- `STRING_SESSION`: create a Pyrogram user session for the assistant account.
- `OWNER_ID`: your numeric Telegram user ID (optional for the current command set).

Do not share your session string or commit credentials.

## 2. Prepare the group
- Add the bot to the group.
- Add the assistant user account to the group.
- Ensure the assistant can join and speak in group voice chats.
- Start a voice chat before issuing `/play`.

## 3. Local setup (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
pip install -r requirements.txt
python main.py
```

Install FFmpeg and ensure it is available on PATH for local use.

## 4. Render
Use Render **New > Blueprint**, select the GitHub repository containing this project, and set the five environment variables listed in `render.yaml`. Deploy as a Background Worker using the included Dockerfile.

## Channel connector
The configured channel is `@youcanplaymusicbyurchoice` with link
`https://t.me/youcanplaymusicbyurchoice`. Add the bot as an administrator
in that channel so it can verify membership. Users will see Join Channel
and Try Again buttons before using music commands.

## Radio stream
Set `STREAM_URL` in Render Environment to a direct audio stream URL. It is
left blank in `.env.example` because no stream URL was supplied yet. `/radio`
will report that the stream is not configured until you add one.
