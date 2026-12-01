import asyncio
import logging
from collections import defaultdict, deque
from pathlib import Path

import yt_dlp
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.enums import ChatMemberStatus
from pytgcalls import PyTgCalls, idle
from pytgcalls import filters as call_filters
from pytgcalls.types import MediaStream, StreamEnded

from config import (API_ID, API_HASH, BOT_TOKEN, STRING_SESSION, OWNER_ID, OWNER_USERNAME, STREAM_URL, FORCE_CHANNEL, CHANNEL_LINK)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("sukuna-x-music")

bot = Client(
    "sukuna_music_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
)
assistant = Client(
    "sukuna_music_assistant",
    api_id=API_ID,
    api_hash=API_HASH,
    session_string=STRING_SESSION,
)
calls = PyTgCalls(assistant)

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)
queues = defaultdict(deque)
playing = {}

def download_audio(search_text: str) -> dict:
    """Search and download one audio track using yt-dlp."""
    options = {
        "format": "bestaudio/best",
        "outtmpl": str(DOWNLOAD_DIR / "%(id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "default_search": "ytsearch1",
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(search_text, download=True)
        if info and "entries" in info:
            info = next((entry for entry in info["entries"] if entry), None)
        if not info:
            raise RuntimeError("No matching audio was found.")

        audio_path = DOWNLOAD_DIR / f"{info['id']}.mp3"
        if not audio_path.exists():
            found = list(DOWNLOAD_DIR.glob(f"{info['id']}.*"))
            if not found:
                raise RuntimeError("The audio file was not created.")
            audio_path = found[0]

        return {
            "title": info.get("title") or "Unknown title",
            "path": str(audio_path),
        }

async def start_next(chat_id: int):
    if not queues[chat_id]:
        playing.pop(chat_id, None)
        return
    track = queues[chat_id].popleft()
    playing[chat_id] = track
    await calls.play(chat_id, MediaStream(track["path"]))
    await bot.send_message(chat_id, f"🎶 **Now playing:** {track['title']}")


async def require_channel_membership(message) -> bool:
    """Return True if the sender is subscribed to the required channel."""
    if not message.from_user:
        return True
    try:
        member = await bot.get_chat_member(FORCE_CHANNEL, message.from_user.id)
        return member.status in (
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER,
        )
    except Exception as exc:
        log.warning("Channel membership check failed: %s", exc)
        await message.reply_text(
            "I couldn't verify your channel membership. Please make sure the bot "
            "is an administrator in the required channel, then try again."
        )
        return False

async def ask_to_join(message):
    await message.reply_text(
        "🔒 **Please join our channel first.**\n\n"
        "After joining, press **Try Again**.",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 Join Channel", url=CHANNEL_LINK)],
            [InlineKeyboardButton("🔄 Try Again", callback_data="check_subscription")],
        ])
    )

@calls.on_update(call_filters.stream_end())
async def on_stream_end(_, update: StreamEnded):
    chat_id = update.chat_id
    old_track = playing.pop(chat_id, None)
    if old_track:
        Path(old_track["path"]).unlink(missing_ok=True)
    try:
        await start_next(chat_id)
    except Exception:
        log.exception("Unable to start next queued track")

@bot.on_message(filters.command("start") & filters.private)
async def start_command(_, message):
    await message.reply_text(
        "🎧 **Sukuna X Music**\n\n"
        "Add the bot and assistant account to your group, start a voice chat, "
        "then use `/play song name`.\n\n"
        "Use /help to see commands.\n\n"
        f"👑 **Bot Owner:** {OWNER_USERNAME}"
    )


@bot.on_callback_query(filters.regex("^check_subscription$"))
async def check_subscription_callback(_, query):
    try:
        member = await bot.get_chat_member(FORCE_CHANNEL, query.from_user.id)
        if member.status in (
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER,
        ):
            await query.message.edit_text(
                "✅ Subscription verified! Send /start to continue."
            )
        else:
            await query.answer("You haven't joined the channel yet.", show_alert=True)
    except Exception as exc:
        log.warning("Subscription retry failed: %s", exc)
        await query.answer(
            "I couldn't verify membership. Ask the bot owner to check channel admin permissions.",
            show_alert=True
        )

@bot.on_message(filters.command("help"))
async def help_command(_, message):
    await message.reply_text(
        "**🎧 Sukuna X Music commands**\n\n"
        "/play song name — play or queue a song\n"
        "/radio — play configured radio stream\n"
        "/skip — skip the current song\n"
        "/pause — pause playback\n"
        "/resume — resume playback\n"
        "/stop — stop playback and clear queue\n"
        "/queue — show the queue\n"
        "/shuffle — shuffle queued songs\n"
        "/clear — clear queued songs\n"
        "/volume 1-200 — set volume\n\n"
        f"👑 **Bot Owner:** {OWNER_USERNAME}"
    )

@bot.on_message(filters.command("play") & filters.group)
async def play_command(_, message):
    if not await require_channel_membership(message):
        return await ask_to_join(message)
    if len(message.command) < 2:
        return await message.reply_text("Usage: `/play song name`")
    status = await message.reply_text("🔎 Searching and preparing audio...")
    try:
        track = await asyncio.to_thread(download_audio, " ".join(message.command[1:]))
        chat_id = message.chat.id
        if chat_id in playing:
            queues[chat_id].append(track)
            await status.edit_text(f"➕ Added to queue: **{track['title']}**")
        else:
            playing[chat_id] = track
            await calls.play(chat_id, MediaStream(track["path"]))
            await status.edit_text(f"🎶 Now playing: **{track['title']}**")
    except Exception as exc:
        playing.pop(message.chat.id, None)
        log.exception("Play command failed")
        await status.edit_text(f"❌ Could not play this request: `{exc}`")


@bot.on_message(filters.command("radio") & filters.group)
async def radio_command(_, message):
    if not await require_channel_membership(message):
        return await ask_to_join(message)
    if not STREAM_URL:
        return await message.reply_text(
            "📻 No stream URL is configured yet. Add `STREAM_URL` in Render Environment."
        )
    chat_id = message.chat.id
    status = await message.reply_text("📻 Connecting to your configured radio stream...")
    try:
        queues[chat_id].clear()
        old = playing.pop(chat_id, None)
        if old:
            Path(old["path"]).unlink(missing_ok=True)
        await calls.play(chat_id, MediaStream(STREAM_URL))
        playing[chat_id] = {"title": "Configured Radio Stream", "path": ""}
        await status.edit_text("📻 **Radio stream is now playing.**")
    except Exception as exc:
        playing.pop(chat_id, None)
        log.exception("Radio playback failed")
        await status.edit_text(f"❌ Could not start radio stream: `{exc}`")

@bot.on_message(filters.command("skip") & filters.group)
async def skip_command(_, message):
    if not await require_channel_membership(message):
        return await ask_to_join(message)
    chat_id = message.chat.id
    if chat_id not in playing:
        return await message.reply_text("Nothing is playing.")
    old = playing.pop(chat_id, None)
    try:
        await calls.leave_call(chat_id)
        if old:
            Path(old["path"]).unlink(missing_ok=True)
        await message.reply_text("⏭ Skipped.")
        await start_next(chat_id)
    except Exception as exc:
        await message.reply_text(f"Skip failed: `{exc}`")

@bot.on_message(filters.command("pause") & filters.group)
async def pause_command(_, message):
    if not await require_channel_membership(message):
        return await ask_to_join(message)
    try:
        await calls.pause(message.chat.id)
        await message.reply_text("⏸ Paused.")
    except Exception as exc:
        await message.reply_text(f"Pause failed: `{exc}`")

@bot.on_message(filters.command("resume") & filters.group)
async def resume_command(_, message):
    if not await require_channel_membership(message):
        return await ask_to_join(message)
    try:
        await calls.resume(message.chat.id)
        await message.reply_text("▶️ Resumed.")
    except Exception as exc:
        await message.reply_text(f"Resume failed: `{exc}`")

@bot.on_message(filters.command("stop") & filters.group)
async def stop_command(_, message):
    if not await require_channel_membership(message):
        return await ask_to_join(message)
    chat_id = message.chat.id
    queues[chat_id].clear()
    old = playing.pop(chat_id, None)
    try:
        await calls.leave_call(chat_id)
    except Exception:
        pass
    if old:
        Path(old["path"]).unlink(missing_ok=True)
    await message.reply_text("⏹ Playback stopped and queue cleared.")

@bot.on_message(filters.command("queue") & filters.group)
async def queue_command(_, message):
    if not await require_channel_membership(message):
        return await ask_to_join(message)
    chat_id = message.chat.id
    lines = []
    if chat_id in playing:
        lines.append(f"▶️ **Playing:** {playing[chat_id]['title']}")
    lines.extend(f"{i}. {track['title']}" for i, track in enumerate(queues[chat_id], 1))
    await message.reply_text("\n".join(lines) if lines else "The queue is empty.")

@bot.on_message(filters.command("shuffle") & filters.group)
async def shuffle_command(_, message):
    if not await require_channel_membership(message):
        return await ask_to_join(message)
    import random
    chat_id = message.chat.id
    items = list(queues[chat_id])
    random.shuffle(items)
    queues[chat_id] = deque(items)
    await message.reply_text("🔀 Queue shuffled." if items else "There are no queued songs.")

@bot.on_message(filters.command("clear") & filters.group)
async def clear_command(_, message):
    if not await require_channel_membership(message):
        return await ask_to_join(message)
    queues[message.chat.id].clear()
    await message.reply_text("🧹 Queued songs cleared.")

@bot.on_message(filters.command("volume") & filters.group)
async def volume_command(_, message):
    if not await require_channel_membership(message):
        return await ask_to_join(message)
    if len(message.command) != 2 or not message.command[1].isdigit():
        return await message.reply_text("Usage: `/volume 1-200`")
    volume = int(message.command[1])
    if not 1 <= volume <= 200:
        return await message.reply_text("Volume must be between 1 and 200.")
    try:
        await calls.change_volume_call(message.chat.id, volume)
        await message.reply_text(f"🔊 Volume set to {volume}.")
    except Exception as exc:
        await message.reply_text(f"Volume change failed: `{exc}`")

async def main():
    await bot.start()
    await assistant.start()
    await calls.start()
    me = await bot.get_me()
    log.info("Bot started as @%s", me.username)
    try:
        await idle()
    finally:
        await calls.stop()
        await assistant.stop()
        await bot.stop()

if __name__ == "__main__":
    asyncio.run(main())
