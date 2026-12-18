import asyncio
import logging
import os
import random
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


# Kerakli kutubxonalarni avtomatik tekshirish va o'rnatish
install_if_missing("aiogram", "aiogram")
install_if_missing("pptx", "python-pptx")
install_if_missing("pypdf", "pypdf")
install_if_missing("docx", "python-docx")

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from docx import Document as DocxDocument
from pptx import Presentation
from pypdf import PdfReader

# @BotFather dan olingan tokenni shu yerga qo'ying:
BOT_TOKEN = "9257976096:AAHiQDjgSeLT82ZoTJnN6Npgc99_InqWtu0"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "biology_bot.db")
UPLOADS_DIR = os.path.join(BASE_DIR, "bio_slides")
os.makedirs(UPLOADS_DIR, exist_ok=True)

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# -------------------- MA'LUMOTLAR BAZASI (SQLite) --------------------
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
            topic TEXT DEFAULT 'Umumiy biologiya',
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

    # Baza bo'sh bo'lsa, boshlang'ich biologiya savollarini qo'shish
    cur.execute("SELECT COUNT(*) FROM questions")
    if cur.fetchone()[0] == 0:
        starter_bio_questions = [
            (
                "Sitologiya",
                "Hujayraning energiya stansiyasi hisoblanadigan organoid qaysi?",
                "Ribosoma",
                "Mitoxondriya",
                "Lizosoma",
                "Golji majmuasi",
                "B",
                10,
            ),
            (
                "Botanika",
                "O'simliklarda fotosintez jarayoni qaysi organoidda kechadi?",
                "Xloroplast",
                "Leykoplast",
                "Vakuola",
                "Yadrocha",
                "A",
                10,
            ),
            (
                "Genetika",
                "DNK molekulasida Adenin (A) qaysi nukleotid bilan juftlashadi?",
                "Guanin (G)",
                "Sitozin (S)",
                "Timin (T)",
                "Uratsil (U)",
                "C",
                15,
            ),
            (
                "Anatomiya",
                "Inson yuragi nechta kameradan iborat?",
                "2 ta",
                "3 ta",
                "4 ta",
                "5 ta",
                "C",
                10,
            ),
        ]
        cur.executemany(
            """
            INSERT INTO questions (topic, question, opt_a, opt_b, opt_c, opt_d, correct_opt, points)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            starter_bio_questions,
        )

    conn.commit()
    conn.close()


def ensure_user(user_id: int, full_name: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT OR IGNORE INTO users (user_id, full_name, score, answered_count) VALUES (?, ?, 0, 0)",
        (user_id, full_name),
    )
    cur.execute("UPDATE users SET full_name = ? WHERE user_id = ?", (full_name, user_id))
    conn.commit()
    conn.close()


# -------------------- SLAYD VA MATNDAN SAVOL TUZISH --------------------
def extract_text_from_file(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    text_parts = []

    if ext == ".pptx":
        prs = Presentation(file_path)
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    text_parts.append(shape.text.strip())
    elif ext == ".pdf":
        reader = PdfReader(file_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text.strip())
    elif ext == ".docx":
        doc = DocxDocument(file_path)
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text.strip())
    elif ext == ".txt":
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text_parts.append(f.read())

    return "\n".join(text_parts)


def generate_questions_from_text(text: str, topic_name: str = "Yuborilgan mavzu") -> int:
    """
    Yuborilgan biologiya matni yoki slayd matnidan avtomatik test savollari tuzadi
    va SQLite bazasiga saqlaydi. Nechta savol tuzilganini qaytaradi.
    """
    # Matnni gaplarga ajratish
    raw_sentences = re.split(r"[.!?\n]+", text)
    sentences = [re.sub(r"\s+", " ", s).strip() for s in raw_sentences if len(s.strip()) >= 30]

    if not sentences:
        return 0

    # Chalg'ituvchi (noto'g'ri) variantlar uchun matndagi barcha biologiya atamalarini yig'ish
    all_words = re.findall(r"[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳʻ’']{5,}", text)
    unique_terms = list({w for w in all_words if not w.isdigit()})

    fallback_bio_terms = [
        "Mitoxondriya",
        "Xloroplast",
        "Ribosoma",
        "Sitologiya",
        "Fotosintez",
        "Xromosoma",
        "Eritrotsit",
        "Leykotsit",
        "Neyron",
        "Membrana",
        "Sitoplazma",
        "Ferment",
    ]

    created_count = 0
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    for sentence in sentences:
        if created_count >= 15:  # Bir yuborishda ko'pi bilan 15 ta savol tuziladi
            break

        words = re.findall(r"[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳʻ’']{5,}", sentence)
        if not words:
            continue

        # Eng uzun va ma'noli kalit so'zni javob sifatida tanlash
        target_word = max(words, key=len)
        question_body = re.sub(
            rf"\b{re.escape(target_word)}\b", "________", sentence, count=1
        )
        if question_body == sentence:
            continue

        # 3 ta noto'g'ri variant tanlash
        distractor_pool = [
            w for w in unique_terms if w.lower() != target_word.lower() and abs(len(w) - len(target_word)) <= 6
        ]
        if len(distractor_pool) < 3:
            distractor_pool.extend(
                [w for w in fallback_bio_terms if w.lower() != target_word.lower()]
            )

        wrong_options = random.sample(list(set(distractor_pool)), k=3)
        options = [target_word] + wrong_options
        random.shuffle(options)

        letters = ["A", "B", "C", "D"]
        correct_letter = letters[options.index(target_word)]

        cur.execute(
            """
            INSERT INTO questions (topic, question, opt_a, opt_b, opt_c, opt_d, correct_opt, points)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                topic_name[:50],
                f"Nuqtalar o'rniga mos keluvchi biologiya atamasini toping:\n«{question_body}»",
                options[0],
                options[1],
                options[2],
                options[3],
                correct_letter,
                10,
            ),
        )
        created_count += 1

    conn.commit()
    conn.close()
    return created_count


# -------------------- INLINE TUGMALAR --------------------
def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🧬 Test boshlash", callback_data="cmd_test"),
                InlineKeyboardButton(text="📊 Natijam", callback_data="cmd_natijam"),
            ],
            [
                InlineKeyboardButton(text="🏆 Top reyting", callback_data="cmd_top"),
                InlineKeyboardButton(text="➕ Mavzu / Slayd yuklash", callback_data="how_to_upload"),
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


# -------------------- YORDAMCHI FUNKSIYALAR --------------------
async def send_random_question(target: Message | CallbackQuery) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, topic, question, opt_a, opt_b, opt_c, opt_d, points
        FROM questions
        ORDER BY RANDOM()
        LIMIT 1
        """
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        text = "Bazada hali savollar yo'q. Biologiyadan matn yoki slayd yuboring!"
        if isinstance(target, CallbackQuery):
            await target.message.answer(text, reply_markup=main_menu_kb())
        else:
            await target.answer(text, reply_markup=main_menu_kb())
        return

    q_id, topic, question, opt_a, opt_b, opt_c, opt_d, points = row
    text = (
        f"🧬 <b>Biologiya testi</b> | Mavzu: <i>{topic}</i>\n"
        f"❓ <b>Savol #{q_id}</b> (+{points} ball):\n\n{question}"
    )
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
    cur.execute("SELECT COUNT(*) FROM questions")
    total_q = cur.fetchone()[0]
    conn.close()

    if not row:
        text = "Natija topilmadi. Avval /start bosing."
    else:
        full_name, score, answered_count = row
        text = (
            f"📊 <b>Sizning biologiya natijangiz</b>\n\n"
            f"👤 O'quvchi: {full_name}\n"
            f"⭐ To'plangan ball: <b>{score}</b>\n"
            f"✅ Yechilgan testlar: <b>{answered_count}</b>\n"
            f"📚 Bazadagi jami savollar: <b>{total_q}</b>"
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
        text = "Reyting jadvali hali bo'sh."
    else:
        lines = ["🏆 <b>Biologiya bilimlari TOP-10</b>\n"]
        medals = {1: "🥇", 2: "🥈", 3: "🥉"}
        for idx, (full_name, score, answered_count) in enumerate(rows, start=1):
            prefix = medals.get(idx, f"{idx}.")
            lines.append(f"{prefix} <b>{full_name}</b> — {score} ball ({answered_count} ta savol)")
        text = "\n".join(lines)

    if isinstance(target, CallbackQuery):
        await target.message.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())
    else:
        await target.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())


# -------------------- BUYRUQLAR --------------------
@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    text = (
        "🧬 <b>Biologiya Test va Slayd Botiga xush kelibsiz!</b>\n\n"
        "Menga biologiyadan <b>mavzu matni</b> yozib yuboring yoki <b>slayd/fayl</b> "
        "(<code>.pptx</code>, <code>.pdf</code>, <code>.docx</code>, <code>.txt</code>) tashlang — "
        "men undan avtomatik test savollari tuzib bazaga qo'shaman!\n\n"
        "<b>Buyruqlar:</b>\n"
        "/start — Asosiy menyu\n"
        "/test — Biologiyadan test boshlash\n"
        "/natijam — Shaxsiy ball va statistika\n"
        "/top — Eng yuqori ball olganlar"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())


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


# -------------------- INLINE CALLBACKLAR --------------------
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


@dp.callback_query(F.data == "how_to_upload")
async def cb_how_to_upload(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(
        "📥 <b>Qanday qilib yangi savol tuzdirish mumkin?</b>\n\n"
        "1️⃣ Shunchaki biologiya darsligidan parcha yoki konspekt matnini shu chatga yuboring.\n"
        "2️⃣ Yoki <b>.pptx (slayd)</b>, <b>.pdf</b>, <b>.docx</b> faylini yuboring.\n\n"
        "Bot matnni o'qib, avtomatik ravishda test savollarini tuzadi!",
        parse_mode="HTML",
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


# -------------------- SLAYD VA MAVZU MATNI QABUL QILISH --------------------
@dp.message(F.document)
async def handle_slide_document(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    doc = message.document
    file_name = doc.file_name or "slayd.pptx"
    ext = os.path.splitext(file_name)[1].lower()

    if ext not in {".pptx", ".pdf", ".docx", ".txt"}:
        await message.answer(
            "⚠️ Iltimos, faqat <b>.pptx</b> (slayd), <b>.pdf</b>, <b>.docx</b> yoki <b>.txt</b> fayl yuboring.",
            parse_mode="HTML",
        )
        return

    wait_msg = await message.answer("⏳ Slayd o'qilmoqda va test savollari tuzilmoqda...")
    local_path = os.path.join(UPLOADS_DIR, f"{message.from_user.id}_{file_name}")

    file_info = await bot.get_file(doc.file_id)
    await bot.download_file(file_info.file_path, destination=local_path)

    extracted_text = extract_text_from_file(local_path)
    topic_title = os.path.splitext(file_name)[0]
    created = generate_questions_from_text(extracted_text, topic_name=topic_title)

    if created > 0:
        await wait_msg.edit_text(
            f"✅ <b>«{file_name}»</b> slaydidan <b>{created} ta</b> yangi biologiya savoli tuzildi va bazaga saqlandi!\n\n"
            "Hoziroq /test buyrug'i orqali yechib ko'rishingiz mumkin.",
            parse_mode="HTML",
            reply_markup=main_menu_kb(),
        )
    else:
        await wait_msg.edit_text(
            "⚠️ Fayl ichidan savol tuzish uchun yetarli matn topilmadi (slaydda faqat rasm bo'lishi mumkin).",
            reply_markup=main_menu_kb(),
        )


@dp.message(F.text)
async def handle_biology_topic_text(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    text = message.text.strip()

    if len(text) < 40:
        await message.answer(
            "🧬 Mavzu matni juda qisqa. Savol tuzishim uchun biologiyadan kamida 1–2 ta to'liq gap yuboring yoki slayd (.pptx/.pdf) tashlang.",
            reply_markup=main_menu_kb(),
        )
        return

    first_line = text.splitlines()[0][:40]
    created = generate_questions_from_text(text, topic_name=first_line)

    if created > 0:
        await message.answer(
            f"✅ Yuborilgan biologiya mavzusidan <b>{created} ta</b> yangi test savoli tuzildi va bazaga qo'shildi!",
            parse_mode="HTML",
            reply_markup=main_menu_kb(),
        )
    else:
        await message.answer(
            "⚠️ Matndan savol ajratib bo'lmadi. Biologik atamalar qatnashgan to'liqroq matn yuboring.",
            reply_markup=main_menu_kb(),
        )


async def main() -> None:
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("DIQQAT: BOT_TOKEN o'rniga @BotFather dan olgan tokeningizni kiriting!")
        return
    init_db()
    print("Biologiya boti muvaffaqiyatli ishga tushdi!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())