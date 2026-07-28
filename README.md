# Telegram Bot for External Content Management — Persian-Speaking Republican Party Channel

*(ربات تلگرامی مدیریت محتوای خارجی کانال حزب جمهوری‌خواهان پارسی‌زبان)*

> You're reading the English version. [Read the Persian version here](README-fa.md).

## Overview

This is an [aiogram](https://docs.aiogram.dev/) (v3)-based Telegram bot that receives forwarded posts (text, photo, video, or albums), rewrites specific political terms in the text according to the channel's editorial line, and republishes the result to the **PRP Association** channel (`@PRP_Association`).

## Exact behavior

1. **Message intake** — The bot listens for any incoming message containing a photo, video, or text (typically posts forwarded to it from other Telegram channels).
2. **Album handling** — For media groups (albums), the bot buffers all parts for 1.5 seconds, then reassembles them into a single grouped post before sending.
3. **Text/caption processing pipeline** (`clean_text` → `replace_islamic_republic` → `replace_revolutionary_guards`):
   - **`clean_text`**: strips any line that starts with `@` (i.e., removes inline usernames/handles left by the original poster, including a preceding blank line if present) and collapses consecutive blank lines into one.
   - **`replace_islamic_republic`**: every occurrence of the phrase **"جمهوری اسلامی"** ("Islamic Republic") that is not already wrapped in `«»` guillemets is replaced by one of six randomly chosen labels, immediately followed by the original phrase in quotation marks. The label pool is: **حکومت تروریستی، رژیم تروریستی، نظام تروریستی، حکومت نامشروع، رژیم نامشروع، نظام نامشروع** (roughly: "terrorist government/regime/system" and "illegitimate government/regime/system").
   - **`replace_revolutionary_guards`**: every occurrence of **"سپاه پاسداران"** ("IRGC" / "Revolutionary Guards") not already inside guillemets is replaced with **"گروه تروریستی «سپاه پاسداران»"** ("the terrorist group 'IRGC'").
4. **Fixed footer** appended to every post:
   - A **"🔗 Source"** line linking back to the original message, built from the forwarded message's chat metadata; falls back to "لینک نامشخص" ("link unknown") if the source channel has no public username.
   - A fixed **"🤝 Join us"** call-to-action line linking to `CHANNEL_LINK`.
5. **Publishing** — The final photo / video / text / album is posted to `CHANNEL_ID` (`@PRP_Association`) using the bot's own credentials, with `parse_mode="HTML"`.
6. **Keep-alive server** — A minimal Flask app exposes `/` (returns `"bot is alive"`) on a background thread, running alongside the aiogram polling loop in the main thread. This is a common pattern to prevent free-tier hosts (e.g. Render) from idling the process.

## Requirements

- Python 3.10+
- `aiogram` (v3)
- `flask`
- A Telegram bot token

## Setup

```bash
pip install aiogram flask
export BOT_TOKEN="123456:ABC-your-token"
python bot.py
```

## Configuration

| Variable       | Description                                                              |
|----------------|---------------------------------------------------------------------------|
| `BOT_TOKEN`    | Telegram Bot API token, read from the environment                        |
| `CHANNEL_ID`   | Hard-coded target channel username (`@PRP_Association`) for republishing |
| `CHANNEL_LINK` | Hard-coded link used in the "join us" call-to-action                    |

## Notes & caveats

- The bot republishes third-party content (forwarded from other channels) alongside automatically inserted political framing. Whoever deploys this bot is responsible for ensuring they have the right to redistribute the source content, and for complying with Telegram's Terms of Service and any applicable law in their jurisdiction.
- The regex-based replacement can match inside longer words or phrases; review output before publishing sensitive content.
- Because the replacement label is chosen at random from `REPLACEMENTS` on each match, identical source text may render differently across separate reposts.

---
[نسخه فارسی / Persian version](README-fa.md)
