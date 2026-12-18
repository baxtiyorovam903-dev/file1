import asyncio
import logging
import os
import re
import sqlite3
import subprocess
import sys


def install_if_missing(package_import: str, pip_name: str) -> None:
    try:
        __import__(package_import)
    except ModuleNotFoundError:
        print(f"'{pip_name}' o'rnatilmoqda, biroz kuting...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
        except subprocess.CalledProcessError:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "--break-system-packages", pip_name]
            )


install_if_missing("aiogram", "aiogram")
install_if_missing("yt_dlp", "yt-dlp")

import yt_dlp
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

# @BotFather dan olingan tokenni shu yerga qo'ying:
BOT_TOKEN = "9149678088:AAHTg2WDLCkcoLYpEtJ80ag29Wh5rtoKhp4"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "video_bot.db")
DOWNLOADS_DIR = os.path.join(BASE_DIR, "downloads")
os.makedirs(DOWNLOADS_DIR, exist_ok=True)

# Telegram Bot API standart fayl hajmi chegarasi (~50 MB)
MAX_TELEGRAM_BYTES = 50 * 1024 * 1024

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# -------------------- SQLITE BAZASI --------------------
def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            full_name TEXT NOT NULL,
            downloads_count INTEGER DEFAULT 0
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            url TEXT NOT NULL,
            title TEXT,
            status TEXT NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()


def ensure_user(user_id: int, full_name: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT OR IGNORE INTO users (user_id, full_name, downloads_count) VALUES (?, ?, 0)",
        (user_id, full_name),
    )
    cur.execute("UPDATE users SET full_name = ? WHERE user_id = ?", (full_name, user_id))
    conn.commit()
    conn.close()


def record_download(user_id: int, url: str, title: str, success: bool) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    status = "SUCCESS" if success else "FAILED"
    cur.execute(
        "INSERT INTO history (user_id, url, title, status) VALUES (?, ?, ?, ?)",
        (user_id, url, title or "Video", status),
    )
    if success:
        cur.execute(
            "UPDATE users SET downloads_count = downloads_count + 1 WHERE user_id = ?",
            (user_id,),
        )
    conn.commit()
    conn.close()


# -------------------- VIDEO YUKLASH FUNKSIYASI --------------------
def extract_url(text: str) -> str | None:
    match = re.search(r"https?://[^\s<>\"']+", text.strip())
    return match.group(0) if match else None


def download_video_sync(url: str, user_id: int) -> tuple[str | None, str, str | None]:
    """
    Havoladan videoni yuklab oladi.
    Qaytaradi: (fayl_yoli, video_nomi, xatolik_matni)
    """
    out_tmpl = os.path.join(DOWNLOADS_DIR, f"{user_id}_%(id)s.%(ext)s")

    ydl_opts = {
        "outtmpl": out_tmpl,
        "format": "best[ext=mp4]/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "max_filesize": MAX_TELEGRAM_BYTES,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get("title") or "Video"
            downloaded_path = ydl.prepare_filename(info)

            if not os.path.exists(downloaded_path):
                base, _ = os.path.splitext(downloaded_path)
                for ext in (".mp4", ".mkv", ".webm", ".mov"):
                    if os.path.exists(base + ext):
                        downloaded_path = base + ext
                        break

            if not os.path.exists(downloaded_path):
                return None, title, "Video fayli topilmadi yoki platforma yuklashga ruxsat bermadi."

            file_size = os.path.getsize(downloaded_path)
            if file_size > MAX_TELEGRAM_BYTES:
                os.remove(downloaded_path)
                return None, title, "Video hajmi Telegram bot limiti (50 MB) dan katta."

            return downloaded_path, title, None

    except yt_dlp.utils.DownloadError as e:
        return None, "Video", f"Yuklab bo'lmadi: {str(e)[:200]}"
    except Exception as e:
        return None, "Video", f"Kutilmagan xatolik: {str(e)[:200]}"


# -------------------- INLINE TUGMALAR --------------------
def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📥 Yordam", callback_data="help_info"),
                InlineKeyboardButton(text="📊 Statistikam", callback_data="my_stats"),
            ],
            [
                InlineKeyboardButton(text="🌐 Platformalar", callback_data="platforms_info"),
            ],
        ]
    )


# -------------------- BUYRUQLAR --------------------
@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    text = (
        "🎬 <b>Video Yuklovchi Botga xush kelibsiz!</b>\n\n"
        "Menga <b>Snapchat</b>, <b>Instagram</b>, <b>TikTok</b>, <b>YouTube</b> yoki boshqa "
        "platformadagi video havolasini (link) yuboring — men uni video ko'rinishida tashlab beraman.\n\n"
        "<b>Buyruqlar:</b>\n"
        "/start — Menyu\n"
        "/stats — Yuklangan videolar statistikasi"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())


@dp.message(Command("stats"))
async def cmd_stats(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT full_name, downloads_count FROM users WHERE user_id = ?",
        (message.from_user.id,),
    )
    row = cur.fetchone()
    conn.close()

    count = row[1] if row else 0
    await message.answer(
        f"📊 <b>Sizning statistikangiz</b>\n\n"
        f"👤 Foydalanuvchi: {message.from_user.full_name}\n"
        f"🎬 Yuklangan videolar soni: <b>{count}</b>",
        parse_mode="HTML",
        reply_markup=main_menu_kb(),
    )


# -------------------- INLINE CALLBACKLAR --------------------
@dp.callback_query(F.data == "help_info")
async def cb_help(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(
        "📌 <b>Qanday ishlatiladi?</b>\n"
        "Shunchaki video havolasini (<code>https://...</code>) nusxalab, shu chatga yuboring.\n"
        "Eslatma: Yopiq (private) akkaunt yoki autentifikatsiya talab qiluvchi ba'zi havolalar ochilmasligi mumkin.",
        parse_mode="HTML",
        reply_markup=main_menu_kb(),
    )


@dp.callback_query(F.data == "my_stats")
async def cb_stats(callback: CallbackQuery) -> None:
    await callback.answer()
    await cmd_stats(callback.message)


@dp.callback_query(F.data == "platforms_info")
async def cb_platforms(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(
        "🌐 <b>Qo'llab-quvvatlanadigan manbalar:</b>\n"
        "• Instagram (Reels, Post videolari)\n"
        "• Snapchat (ochiq Spotlight/havolalar)\n"
        "• TikTok, YouTube, X/Twitter, Pinterest va boshqa ko'plab saytlar.",
        parse_mode="HTML",
        reply_markup=main_menu_kb(),
    )


# -------------------- HAVOLA QABUL QILISH VA VIDEO YUBORISH --------------------
@dp.message(F.text)
async def handle_link_message(message: Message) -> None:
    user_id = message.from_user.id
    ensure_user(user_id, message.from_user.full_name)

    url = extract_url(message.text)
    if not url:
        await message.answer(
            "⚠️ Iltimos, <code>http://</code> yoki <code>https://</code> bilan boshlanadigan video havolasi yuboring.",
            parse_mode="HTML",
            reply_markup=main_menu_kb(),
        )
        return

    status_msg = await message.answer("⏳ Havola tekshirilmoqda va video yuklanmoqda...")

    # Event loop bloklanmasligi uchun yuklashni alohida oqimda bajarish
    video_path, title, error_msg = await asyncio.to_thread(download_video_sync, url, user_id)

    if error_msg or not video_path:
        record_download(user_id, url, title, success=False)
        await status_msg.edit_text(
            f"❌ {error_msg or 'Videoni yuklab bo‘lmadi.'}",
            reply_markup=main_menu_kb(),
        )
        return

    try:
        await status_msg.edit_text("📤 Video Telegram'ga yuborilmoqda...")
        await message.answer_video(
            video=FSInputFile(video_path),
            caption=f"🎬 <b>{title[:150]}</b>",
            parse_mode="HTML",
            reply_markup=main_menu_kb(),
        )
        record_download(user_id, url, title, success=True)
        await status_msg.delete()
    except Exception as e:
        record_download(user_id, url, title, success=False)
        await status_msg.edit_text(
            f"❌ Videoni yuborishda xatolik: {str(e)[:200]}",
            reply_markup=main_menu_kb(),
        )
    finally:
        # Disk to'lib qolmasligi uchun vaqtinchalik faylni o'chirish
        if os.path.exists(video_path):
            try:
                os.remove(video_path)
            except OSError:
                pass


async def main() -> None:
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("DIQQAT: BOT_TOKEN o'rniga @BotFather dan olgan tokeningizni kiriting!")
        return
    init_db()
    print("Video yuklovchi bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())