# Sukuna X Music — Telegram VC Music Bot

**Bot owner displayed in `/start` and `/help`: @kingofcursesX**

## Features
- `/play <song name>` — search and play audio, or add it to the queue
- `/radio` — play the configured radio stream from `STREAM_URL`
- `/skip` — skip current track
- `/pause` and `/resume` — control playback
- `/stop` — stop playback and clear queue
- `/queue` — display queued tracks
- `/shuffle` — shuffle queued tracks
- `/clear` — clear queued tracks
- `/volume 1-200` — change playback volume
- `/help` — show commands

## Project files
- `main.py` — bot commands and voice-chat playback
- `config.py` — reads environment variables
- `requirements.txt` — Python dependencies
- `.env.example` — example environment variable file
- `render.yaml` and `Dockerfile` — Render Background Worker deployment
- `Procfile` — worker start command for compatible hosts
- `runtime.txt` — Python runtime hint
- `.gitignore` and `.dockerignore` — exclude secrets and temporary files
- `SETUP.md` — installation and deployment steps
- `START.md` — quick start guide

## Channel connector / force join
- Required channel: `@youcanplaymusicbyurchoice`
- Join link: `https://t.me/youcanplaymusicbyurchoice`
- Add the bot as an administrator in that channel so it can check membership.
- Users must join the channel and press **Try Again** before using music commands.

## Radio stream
- Set `STREAM_URL` in Render Environment to a direct, supported audio stream URL.
- If you do not have a stream URL yet, leave it blank; `/radio` will explain that it is not configured.

## Important Telegram setup
1. Create a bot using BotFather and copy its token.
2. Get `API_ID` and `API_HASH` from Telegram's developer tools.
3. Generate a Pyrogram **user** string session for the assistant account.
4. Add both the bot and assistant user account to your group.
5. Give the bot the required group permissions. The assistant account must be able to join and speak in the voice chat.
6. Start a group voice chat before using `/play`.

## Deploy on Render
1. Upload this folder to a GitHub repository.
2. In Render select **New > Blueprint** and connect the repository.
3. Add `API_ID`, `API_HASH`, `BOT_TOKEN`, `STRING_SESSION`, and `OWNER_ID` as environment variables.
4. Deploy. This project uses a **Background Worker**; it does not need a web port.

## Local run
1. Install Python 3.11 and FFmpeg.
2. Copy `.env.example` to `.env` and fill in your own values.
3. Run `pip install -r requirements.txt`.
4. Run `python main.py`.

## Security and usage
- Never upload `.env`, bot tokens, API hashes, or session strings to GitHub.
- If a credential has been exposed, revoke or regenerate it.
- Use audio you have permission to stream and follow the source platform's terms.
- This is a starter project. Test in a private group first; PyTgCalls APIs and audio-source extraction can change, so dependency compatibility may need adjustment.
