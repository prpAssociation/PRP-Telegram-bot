import asyncio
import re
import random
import os
import threading
from collections import defaultdict
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, InputMediaPhoto, InputMediaVideo
from flask import Flask

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_LINK = "https://t.me/PRP_Association/4"
CHANNEL_ID = "@PRP_Association"

bot = Bot(token=TOKEN)
dp = Dispatcher()
app = Flask(__name__)

REPLACEMENTS = [
    "حکومت تروریستی",
    "رژیم تروریستی",
    "نظام تروریستی",
    "حکومت نامشروع",
    "رژیم نامشروع",
    "نظام نامشروع",
]

def replace_islamic_republic(text: str) -> str:
    if not text:
        return ""

    pattern = r'(?<!«)جمهوری اسلامی(?!»\s(?:حکومت|رژیم|نظام))'

    def repl(match):
        return f"{random.choice(REPLACEMENTS)} «جمهوری اسلامی»"

    return re.sub(pattern, repl, text)

def replace_revolutionary_guards(text: str) -> str:
    if not text:
        return ""

    pattern = r'(?<!«)سپاه پاسداران(?!»\s(?:حکومت|رژیم|نظام))'

    def repl(match):
        return f"گروه تروریستی «سپاه پاسداران»"

    return re.sub(pattern, repl, text)


def build_source(chat_title: str, message_link: str):
    return f'🔗 منبع: <a href="{message_link}">{chat_title}</a>'


def build_cta():
    return f'🤝 <b><a href="{CHANNEL_LINK}">به ما بپیوندید.</a></b>'

def clean_text(text: str) -> str:
    if not text:
        return ""

    lines = text.split("\n")

    cleaned = []
    skip_next_empty = False

    for i in range(len(lines)):
        line = lines[i].strip()

        # حذف خط‌های @
        if line.startswith("@"):
            # اگر خط قبلی خالی بود حذفش کن (با نگاه عقب)
            if cleaned and cleaned[-1] == "":
                cleaned.pop()
            continue

        cleaned.append(lines[i])

    # حذف چند خط خالی پشت سر هم
    final = []
    prev_empty = False

    for line in cleaned:
        if line.strip() == "":
            if prev_empty:
                continue
            prev_empty = True
        else:
            prev_empty = False

        final.append(line)

    return "\n".join(final).strip()

def build_caption(original_text: str, source: str, cta: str):
    text = clean_text(original_text)
    text = replace_islamic_republic(text)
    text = replace_revolutionary_guards(text)
    return f"{text}\n\n{source}\n\n{cta}"

media_cache = defaultdict(list)
media_tasks = {}

async def send_album(bot, chat_id, items, caption):

    media = []

    for i, msg in enumerate(items):

        if msg.photo:
            media.append(
                InputMediaPhoto(
                    media=msg.photo[-1].file_id,
                    caption=caption if i == 0 else None,
                    parse_mode="HTML"
                )
            )

        elif msg.video:
            media.append(
                InputMediaVideo(
                    media=msg.video.file_id,
                    caption=caption if i == 0 else None,
                    parse_mode="HTML"
                )
            )

    await bot.send_media_group(chat_id=chat_id, media=media)

async def process_media_group(bot, media_group_id, chat_id):

    await asyncio.sleep(1.5)  # صبر برای کامل شدن گروه

    messages = media_cache.pop(media_group_id, [])

    if not messages:
        return

    first = messages[0]

    chat_title = first.forward_from_chat.title if first.forward_from_chat else "کانال"

    username = first.forward_from_chat.username if first.forward_from_chat else None

    if username:
        message_link = f"https://t.me/{username}/{first.forward_from_message_id}"
    else:
        message_link = "لینک نامشخص"

    source = f'🔗 منبع: <a href="{message_link}">{chat_title}</a>'
    cta = f'🤝 <b><a href="{CHANNEL_LINK}">به ما بپیوندید.</a></b>'

    caption = (clean_text(first.caption) or "") + "\n\n" + source + "\n\n" + cta

    await send_album(bot, chat_id, messages, caption)

@dp.message(F.media_group_id)
async def handle_album(message: Message):
    # فعلاً ساده‌ترین نسخه: فقط اولین آیتم رو هندل می‌کنیم
    # (بعداً کاملش می‌کنیم با cache)

    group_id = message.media_group_id

    media_cache[group_id].append(message)

    # اگر قبلاً task ساخته نشده
    if group_id not in media_tasks:

        media_tasks[group_id] = asyncio.create_task(
            process_media_group(bot, group_id, CHANNEL_ID)
        )


@dp.message(F.photo | F.video | F.text)
async def handle_single(message: Message):

    chat_title = message.forward_from_chat.title if message.forward_from_chat else "کانال"
    username = message.forward_from_chat.username if message.forward_from_chat else None

    if username:
        message_link = f"https://t.me/{username}/{message.forward_from_message_id}"
    else:
        message_link = "لینک نامشخص"

    source = build_source(chat_title, message_link)
    cta = build_cta()

    caption = build_caption(message.caption or message.text or "", source, cta)

    if message.photo:
        await bot.send_photo(
            chat_id=CHANNEL_ID,
            photo=message.photo[-1].file_id,
            caption=caption,
            parse_mode="HTML"
        )

    elif message.video:
        await bot.send_video(
            chat_id=CHANNEL_ID,
            video=message.video.file_id,
            caption=caption,
            parse_mode="HTML"
        )

    else:
        await bot.send_message(
            chat_id=CHANNEL_ID,
            text=caption,
            parse_mode="HTML"
        )


@app.route("/")
def home():
    return "bot is alive"

async def main():
    await dp.start_polling(bot)

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    threading.Thread(target=run_web).start()
    
    asyncio.run(main())
