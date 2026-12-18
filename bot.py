import asyncio
import logging
import os
import sqlite3
import subprocess
import sys

# aiogram kutubxonasi o'rnatilmagan bo'lsa, avtomatik o'rnatish
try:
    from aiogram import Bot, Dispatcher, F
    from aiogram.filters import Command, CommandStart
    from aiogram.types import (
        CallbackQuery,
        FSInputFile,
        InlineKeyboardButton,
        InlineKeyboardMarkup,
        Message,
    )
except ModuleNotFoundError:
    print("aiogram kutubxonasi topilmadi. Avtomatik o'rnatilmoqda, biroz kuting...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "aiogram"])
    except subprocess.CalledProcessError:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--break-system-packages", "aiogram"]
        )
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
BOT_TOKEN = "9007601649:AAHlGtoixpjU8OVi41bLyIMxhT68UPTnWgw"

# Fayl joylashgan papka yo'llari
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "bot_data.db")
IMAGES_DIR = os.path.join(BASE_DIR, "images")
SLIDES_DIR = os.path.join(BASE_DIR, "slides")

# Kerakli papkalarni avtomatik yaratish
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(SLIDES_DIR, exist_ok=True)

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            full_name TEXT NOT NULL,
            score INTEGER DEFAULT 0,
            answered_count INTEGER DEFAULT 0
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            opt_a TEXT NOT NULL,
            opt_b TEXT NOT NULL,
            opt_c TEXT NOT NULL,
            opt_d TEXT NOT NULL,
            correct_opt TEXT NOT NULL,
            points INTEGER DEFAULT 10
        )
        """
    )

    cur.execute("SELECT COUNT(*) FROM questions")
    if cur.fetchone()[0] == 0:
        sample_questions = [
            (
                "Python'da ro'yxat (list) qaysi qavs bilan yaratiladi?",
                "{}",
                "[]",
                "()",
                "<>",
                "B",
                10,
            ),
            (
                "SQLite ma'lumotlar bazasi qanday saqlanadi?",
                "Alohida serverda",
                "Faqat RAM xotirada",
                "Bitta lokal faylda",
                "Faqat bulutda",
                "C",
                10,
            ),
            (
                "aiogram kutubxonasi qaysi dasturlash paradigmasiga asoslangan?",
                "Sinxron (blocking)",
                "Asinxron (asyncio)",
                "Faqat protsedural",
                "Kompilyatsiyalanuvchi",
                "B",
                15,
            ),
            (
                "Python'da funksiya qaysi kalit so'z bilan e'lon qilinadi?",
                "func",
                "function",
                "def",
                "define",
                "C",
                10,
            ),
        ]
        cur.executemany(
            """
            INSERT INTO questions (question, opt_a, opt_b, opt_c, opt_d, correct_opt, points)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            sample_questions,
        )

    conn.commit()
    conn.close()


def ensure_user(user_id: int, full_name: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR IGNORE INTO users (user_id, full_name, score, answered_count)
        VALUES (?, ?, 0, 0)
        """,
        (user_id, full_name),
    )
    cur.execute(
        "UPDATE users SET full_name = ? WHERE user_id = ?",
        (full_name, user_id),
    )
    conn.commit()
    conn.close()


def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📝 Test boshlash", callback_data="cmd_test"),
                InlineKeyboardButton(text="📊 Natijam", callback_data="cmd_natijam"),
            ],
            [
                InlineKeyboardButton(text="🏆 Top reyting", callback_data="cmd_top"),
                InlineKeyboardButton(text="🖼 Rasm olish", callback_data="send_image"),
            ],
            [
                InlineKeyboardButton(text="📑 Slayd olish", callback_data="send_slide"),
            ],
        ]
    )


def question_kb(q_id: int, opt_a: str, opt_b: str, opt_c: str, opt_d: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=f"A) {opt_a}", callback_data=f"ans:{q_id}:A"),
                InlineKeyboardButton(text=f"B) {opt_b}", callback_data=f"ans:{q_id}:B"),
            ],
            [
                InlineKeyboardButton(text=f"C) {opt_c}", callback_data=f"ans:{q_id}:C"),
                InlineKeyboardButton(text=f"D) {opt_d}", callback_data=f"ans:{q_id}:D"),
            ],
            [
                InlineKeyboardButton(text="➡️ Keyingi savol", callback_data="cmd_test"),
            ],
        ]
    )


async def send_random_question(target: Message | CallbackQuery) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, question, opt_a, opt_b, opt_c, opt_d, points
        FROM questions
        ORDER BY RANDOM()
        LIMIT 1
        """
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        text = "Hozircha bazada savollar yo'q."
        if isinstance(target, CallbackQuery):
            await target.message.answer(text)
        else:
            await target.answer(text)
        return

    q_id, question, opt_a, opt_b, opt_c, opt_d, points = row
    text = f"❓ <b>Savol #{q_id}</b> (+{points} ball):\n\n{question}"
    kb = question_kb(q_id, opt_a, opt_b, opt_c, opt_d)

    if isinstance(target, CallbackQuery):
        await target.message.answer(text, reply_markup=kb, parse_mode="HTML")
    else:
        await target.answer(text, reply_markup=kb, parse_mode="HTML")


async def send_user_result(target: Message | CallbackQuery, user_id: int) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT full_name, score, answered_count FROM users WHERE user_id = ?",
        (user_id,),
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        text = "Natija topilmadi. Avval /start bosing."
    else:
        full_name, score, answered_count = row
        text = (
            f"📊 <b>Sizning natijangiz</b>\n\n"
            f"👤 Foydalanuvchi: {full_name}\n"
            f"⭐ Umumiy ball: <b>{score}</b>\n"
            f"✅ Javob berilgan savollar: <b>{answered_count}</b>"
        )

    if isinstance(target, CallbackQuery):
        await target.message.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())
    else:
        await target.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())


async def send_top_users(target: Message | CallbackQuery) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT full_name, score, answered_count
        FROM users
        ORDER BY score DESC, answered_count DESC
        LIMIT 10
        """
    )
    rows = cur.fetchall()
    conn.close()

    if not rows:
        text = "Reyting hali bo'sh."
    else:
        lines = ["🏆 <b>TOP-10 Foydalanuvchilar</b>\n"]
        medals = {1: "🥇", 2: "🥈", 3: "🥉"}
        for idx, (full_name, score, answered_count) in enumerate(rows, start=1):
            prefix = medals.get(idx, f"{idx}.")
            lines.append(f"{prefix} <b>{full_name}</b> — {score} ball ({answered_count} ta savol)")
        text = "\n".join(lines)

    if isinstance(target, CallbackQuery):
        await target.message.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())
    else:
        await target.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    text = (
        "Assalomu alaykum! Bot 24/7 rejimda ishlaydi.\n\n"
        "Buyruqlar:\n"
        "/start — Asosiy menyu\n"
        "/test — Test savollarini boshlash\n"
        "/natijam — Ball va statistikangiz\n"
        "/top — Eng yuqori ball olganlar"
    )
    await message.answer(text, reply_markup=main_menu_kb())


@dp.message(Command("test"))
async def cmd_test(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    await send_random_question(message)


@dp.message(Command("natijam"))
async def cmd_natijam(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    await send_user_result(message, message.from_user.id)


@dp.message(Command("top"))
async def cmd_top(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    await send_top_users(message)


@dp.callback_query(F.data == "cmd_test")
async def cb_test(callback: CallbackQuery) -> None:
    await callback.answer()
    ensure_user(callback.from_user.id, callback.from_user.full_name)
    await send_random_question(callback)


@dp.callback_query(F.data == "cmd_natijam")
async def cb_natijam(callback: CallbackQuery) -> None:
    await callback.answer()
    ensure_user(callback.from_user.id, callback.from_user.full_name)
    await send_user_result(callback, callback.from_user.id)


@dp.callback_query(F.data == "cmd_top")
async def cb_top(callback: CallbackQuery) -> None:
    await callback.answer()
    ensure_user(callback.from_user.id, callback.from_user.full_name)
    await send_top_users(callback)


@dp.callback_query(F.data == "send_image")
async def cb_send_image(callback: CallbackQuery) -> None:
    await callback.answer()
    image_path = os.path.join(IMAGES_DIR, "sample.jpg")
    if os.path.exists(image_path):
        await callback.message.answer_photo(
            photo=FSInputFile(image_path),
            caption="🖼 Siz so'ragan rasm.",
            reply_markup=main_menu_kb(),
        )
    else:
        await callback.message.answer(
            "Rasm fayli topilmadi. `images` papkasiga `sample.jpg` nomli rasm joylashtiring.",
            reply_markup=main_menu_kb(),
        )


@dp.callback_query(F.data == "send_slide")
async def cb_send_slide(callback: CallbackQuery) -> None:
    await callback.answer()
    slide_path = os.path.join(SLIDES_DIR, "presentation.pptx")
    if os.path.exists(slide_path):
        await callback.message.answer_document(
            document=FSInputFile(slide_path),
            caption="📑 Siz so'ragan slayd.",
            reply_markup=main_menu_kb(),
        )
    else:
        await callback.message.answer(
            "Slayd fayli topilmadi. `slides` papkasiga `presentation.pptx` nomli fayl joylashtiring.",
            reply_markup=main_menu_kb(),
        )


@dp.callback_query(F.data.startswith("ans:"))
async def cb_answer_question(callback: CallbackQuery) -> None:
    await callback.answer()
    _, q_id_str, chosen_opt = callback.data.split(":")
    q_id = int(q_id_str)
    user_id = callback.from_user.id
    ensure_user(user_id, callback.from_user.full_name)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT correct_opt, points FROM questions WHERE id = ?", (q_id,))
    q_row = cur.fetchone()

    if not q_row:
        conn.close()
        await callback.message.answer("Savol topilmadi.")
        return

    correct_opt, points = q_row
    is_correct = chosen_opt == correct_opt
    earned = points if is_correct else 0

    cur.execute(
        """
        UPDATE users
        SET score = score + ?, answered_count = answered_count + 1
        WHERE user_id = ?
        """,
        (earned, user_id),
    )
    conn.commit()
    conn.close()

    next_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="➡️ Keyingi savol", callback_data="cmd_test")],
            [InlineKeyboardButton(text="📊 Natijam", callback_data="cmd_natijam")],
        ]
    )

    if is_correct:
        result_text = f"✅ To'g'ri javob! +{earned} ball qo'shildi."
    else:
        result_text = f"❌ Noto'g'ri. To'g'ri javob: <b>{correct_opt}</b>."

    await callback.message.answer(result_text, parse_mode="HTML", reply_markup=next_kb)


@dp.message()
async def fallback_handler(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    await message.answer(
        "Bot 24/7 ishlamoqda. Quyidagi menyu yoki /test, /natijam, /top buyruqlaridan foydalaning:",
        reply_markup=main_menu_kb(),
    )


async def main() -> None:
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("DIQQAT: BOT_TOKEN o'rniga @BotFather dan olgan tokeningizni kiriting!")
        return
    init_db()
    print("Bot muvaffaqiyatli ishga tushdi!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())