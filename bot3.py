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
        print(f"Installing '{pip_name}', please wait...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
        except subprocess.CalledProcessError:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "--break-system-packages", pip_name]
            )


install_if_missing("aiogram", "aiogram")
install_if_missing("sympy", "sympy")

import sympy as sp
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

# Put your @BotFather token here:
BOT_TOKEN = "9200573646:AAHbwhf-rVvZfDDk4ZwfQ_FDYSHBdZp4UQ4"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "math_bot.db")

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# -------------------- DATABASE (SQLite) --------------------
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
        CREATE TABLE IF NOT EXISTS math_tests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            problem TEXT NOT NULL,
            opt_a TEXT NOT NULL,
            opt_b TEXT NOT NULL,
            opt_c TEXT NOT NULL,
            opt_d TEXT NOT NULL,
            correct_opt TEXT NOT NULL,
            points INTEGER DEFAULT 10
        )
        """
    )

    cur.execute("SELECT COUNT(*) FROM math_tests")
    if cur.fetchone()[0] == 0:
        starter_tests = [
            ("Solve: 2x + 6 = 16", "x = 3", "x = 5", "x = 7", "x = 11", "B", 10),
            ("Calculate: 12^2 - 4 * 9", "108", "112", "96", "120", "A", 10),
            ("Find x: x / 4 + 3 = 8", "x = 12", "x = 16", "x = 20", "x = 44", "C", 15),
            ("Simplify: 3(4 + 2) - 5", "11", "13", "15", "19", "B", 10),
        ]
        cur.executemany(
            """
            INSERT INTO math_tests (problem, opt_a, opt_b, opt_c, opt_d, correct_opt, points)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            starter_tests,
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


# -------------------- MATH SOLVER ENGINE --------------------
def normalize_math_expr(expr: str) -> str:
    cleaned = expr.strip().replace("^", "**").replace("×", "*").replace("÷", "/")
    # Insert multiplication between number and variable or parenthesis, e.g., 2x -> 2*x, 3(x+1) -> 3*(x+1)
    cleaned = re.sub(r"(\d)\s*([a-zA-Z(])", r"\1*\2", cleaned)
    cleaned = re.sub(r"([a-zA-Z)])\s*(\()", r"\1*\2", cleaned)
    return cleaned


def solve_math_exercise(raw_text: str) -> str:
    text = raw_text.strip()
    if not text:
        return "Please send a math expression or equation (e.g., `2*(8 + 4) - 6` or `2x + 4 = 12`)."

    try:
        # Check if it's an equation with '='
        if "=" in text:
            parts = text.split("=")
            if len(parts) != 2:
                return "Please send a single equation with one `=` sign."
            left_str, right_str = normalize_math_expr(parts[0]), normalize_math_expr(parts[1])
            left_expr = sp.sympify(left_str)
            right_expr = sp.sympify(right_str)
            equation = sp.Eq(left_expr, right_expr)

            symbols = sorted(equation.free_symbols, key=lambda s: s.name)
            if not symbols:
                is_true = bool(sp.simplify(left_expr - right_expr) == 0)
                return f"Statement: <code>{text}</code>\nResult: <b>{'True' if is_true else 'False'}</b>"

            target_var = symbols[0]
            solutions = sp.solve(equation, target_var)
            sol_formatted = ", ".join(f"{target_var} = {sp.simplify(s)}" for s in solutions)
            return (
                f"🧮 <b>Equation Solved</b>\n"
                f"Exercise: <code>{text}</code>\n"
                f"Solution: <b>{sol_formatted if solutions else 'No real solution'}</b>"
            )

        # Otherwise treat as a numerical or algebraic expression
        norm_expr = normalize_math_expr(text)
        expr = sp.sympify(norm_expr)
        simplified = sp.simplify(expr)

        if not simplified.free_symbols:
            evaluated = sp.N(simplified)
            # Show clean integer/rational if exact
            if simplified.is_Integer or simplified.is_Rational:
                exact_str = str(simplified)
                if simplified.is_Rational and not simplified.is_Integer:
                    exact_str += f" ({float(evaluated):.4f})"
                return (
                    f"🧮 <b>Math Exercise Solved</b>\n"
                    f"Expression: <code>{text}</code>\n"
                    f"Answer: <b>{exact_str}</b>"
                )
            return (
                f"🧮 <b>Math Exercise Solved</b>\n"
                f"Expression: <code>{text}</code>\n"
                f"Answer: <b>{float(evaluated):.6g}</b>"
            )

        factored = sp.factor(simplified)
        return (
            f"🧮 <b>Algebraic Expression</b>\n"
            f"Expression: <code>{text}</code>\n"
            f"Simplified: <b>{simplified}</b>\n"
            f"Factored: <b>{factored}</b>"
        )

    except Exception:
        return (
            "⚠️ Could not parse this as a math exercise.\n"
            "Try examples like:\n"
            "• <code>(15 + 5) * 3 - 9 / 3</code>\n"
            "• <code>2x + 7 = 19</code>\n"
            "• <code>x^2 - 5x + 6 = 0</code>"
        )


# -------------------- INLINE KEYBOARDS --------------------
def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="➕ Math Practice (/test)", callback_data="cmd_test"),
                InlineKeyboardButton(text="📊 My Score (/natijam)", callback_data="cmd_natijam"),
            ],
            [
                InlineKeyboardButton(text="🏆 Top Scores (/top)", callback_data="cmd_top"),
                InlineKeyboardButton(text="💡 Example Exercises", callback_data="show_examples"),
            ],
        ]
    )


def test_options_kb(q_id: int, opt_a: str, opt_b: str, opt_c: str, opt_d: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=f"A) {opt_a}", callback_data=f"mans:{q_id}:A"),
                InlineKeyboardButton(text=f"B) {opt_b}", callback_data=f"mans:{q_id}:B"),
            ],
            [
                InlineKeyboardButton(text=f"C) {opt_c}", callback_data=f"mans:{q_id}:C"),
                InlineKeyboardButton(text=f"D) {opt_d}", callback_data=f"mans:{q_id}:D"),
            ],
            [
                InlineKeyboardButton(text="➡️ Next Exercise", callback_data="cmd_test"),
            ],
        ]
    )


# -------------------- HELPERS --------------------
async def send_math_test(target: Message | CallbackQuery) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, problem, opt_a, opt_b, opt_c, opt_d, points
        FROM math_tests
        ORDER BY RANDOM()
        LIMIT 1
        """
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        text = "No math test exercises found in the database."
        if isinstance(target, CallbackQuery):
            await target.message.answer(text, reply_markup=main_menu_kb())
        else:
            await target.answer(text, reply_markup=main_menu_kb())
        return

    q_id, problem, opt_a, opt_b, opt_c, opt_d, points = row
    text = f"🧮 <b>Math Exercise #{q_id}</b> (+{points} pts):\n\n<b>{problem}</b>"
    kb = test_options_kb(q_id, opt_a, opt_b, opt_c, opt_d)

    if isinstance(target, CallbackQuery):
        await target.message.answer(text, reply_markup=kb, parse_mode="HTML")
    else:
        await target.answer(text, reply_markup=kb, parse_mode="HTML")


async def send_user_score(target: Message | CallbackQuery, user_id: int) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT full_name, score, answered_count FROM users WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()

    if not row:
        text = "No score found yet. Send /start first."
    else:
        full_name, score, answered_count = row
        text = (
            f"📊 <b>Your Math Stats</b>\n\n"
            f"👤 Name: {full_name}\n"
            f"⭐ Score: <b>{score}</b>\n"
            f"✅ Solved exercises: <b>{answered_count}</b>"
        )

    if isinstance(target, CallbackQuery):
        await target.message.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())
    else:
        await target.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())


async def send_top_scores(target: Message | CallbackQuery) -> None:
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
        text = "Leaderboard is empty."
    else:
        lines = ["🏆 <b>TOP-10 Math Solvers</b>\n"]
        medals = {1: "🥇", 2: "🥈", 3: "🥉"}
        for idx, (full_name, score, answered_count) in enumerate(rows, start=1):
            prefix = medals.get(idx, f"{idx}.")
            lines.append(f"{prefix} <b>{full_name}</b> — {score} pts ({answered_count} solved)")
        text = "\n".join(lines)

    if isinstance(target, CallbackQuery):
        await target.message.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())
    else:
        await target.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())


# -------------------- COMMANDS --------------------
@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    text = (
        "🧮 <b>Math Exercise Solver Bot</b>\n\n"
        "Send any math expression or equation and I will solve it.\n\n"
        "<b>Commands:</b>\n"
        "/start — Main menu\n"
        "/test — Practice math exercise\n"
        "/natijam — Your score & stats\n"
        "/top — Top scores"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())


@dp.message(Command("test"))
async def cmd_test(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    await send_math_test(message)


@dp.message(Command("natijam"))
async def cmd_natijam(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    await send_user_score(message, message.from_user.id)


@dp.message(Command("top"))
async def cmd_top(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    await send_top_scores(message)


# -------------------- INLINE CALLBACKS --------------------
@dp.callback_query(F.data == "cmd_test")
async def cb_test(callback: CallbackQuery) -> None:
    await callback.answer()
    ensure_user(callback.from_user.id, callback.from_user.full_name)
    await send_math_test(callback)


@dp.callback_query(F.data == "cmd_natijam")
async def cb_natijam(callback: CallbackQuery) -> None:
    await callback.answer()
    ensure_user(callback.from_user.id, callback.from_user.full_name)
    await send_user_score(callback, callback.from_user.id)


@dp.callback_query(F.data == "cmd_top")
async def cb_top(callback: CallbackQuery) -> None:
    await callback.answer()
    ensure_user(callback.from_user.id, callback.from_user.full_name)
    await send_top_scores(callback)


@dp.callback_query(F.data == "show_examples")
async def cb_examples(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(
        "💡 <b>Try sending one of these:</b>\n"
        "• <code>(25 + 15) / 4 + 3^2</code>\n"
        "• <code>4x - 8 = 12</code>\n"
        "• <code>x^2 - 4 = 0</code>",
        parse_mode="HTML",
        reply_markup=main_menu_kb(),
    )


@dp.callback_query(F.data.startswith("mans:"))
async def cb_answer_math_test(callback: CallbackQuery) -> None:
    await callback.answer()
    _, q_id_str, chosen_opt = callback.data.split(":")
    q_id = int(q_id_str)
    user_id = callback.from_user.id
    ensure_user(user_id, callback.from_user.full_name)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT correct_opt, points FROM math_tests WHERE id = ?", (q_id,))
    row = cur.fetchone()

    if not row:
        conn.close()
        await callback.message.answer("Exercise not found.")
        return

    correct_opt, points = row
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
            [InlineKeyboardButton(text="➡️ Next Exercise", callback_data="cmd_test")],
            [InlineKeyboardButton(text="📊 My Score", callback_data="cmd_natijam")],
        ]
    )

    if is_correct:
        msg = f"✅ Correct! +{earned} points."
    else:
        msg = f"❌ Incorrect. Correct answer: <b>{correct_opt}</b>."

    await callback.message.answer(msg, parse_mode="HTML", reply_markup=next_kb)


@dp.message(F.text)
async def handle_math_exercise(message: Message) -> None:
    ensure_user(message.from_user.id, message.from_user.full_name)
    solution_text = solve_math_exercise(message.text)
    await message.answer(solution_text, parse_mode="HTML", reply_markup=main_menu_kb())


async def main() -> None:
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("WARNING: Replace BOT_TOKEN with your real token from @BotFather!")
        return
    init_db()
    print("Math bot is running...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())