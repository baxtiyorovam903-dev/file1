import asyncio
import logging
import os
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
install_if_missing("PIL", "Pillow")

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

# @BotFather dan olingan tokenni shu yerga qo'ying:
BOT_TOKEN = "9280598308:AAF1j3FtnAI4Eec1OwFmES3hAUfh4aW_COs"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_DIR = os.path.join(BASE_DIR, "temp_images")
os.makedirs(TEMP_DIR, exist_ok=True)

# Har bir foydalanuvchining oxirgi yuborgan rasmi yo'lini saqlash
user_last_photo: dict[int, str] = {}

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def editor_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⚫ Oq-qora", callback_data="edit:bw"),
                InlineKeyboardButton(text="🔄 90° burish", callback_data="edit:rotate"),
            ],
            [
                InlineKeyboardButton(text="↔️ Aks ettirish", callback_data="edit:flip"),
                InlineKeyboardButton(text="🌫 Xiralashtirish", callback_data="edit:blur"),
            ],
            [
                InlineKeyboardButton(text="☀️ Yorqinroq", callback_data="edit:bright"),
                InlineKeyboardButton(text="🌗 Kontrast", callback_data="edit:contrast"),
            ],
            [
                InlineKeyboardButton(text="🖼 Kichraytirish (50%)", callback_data="edit:resize50"),
            ],
        ]
    )


def apply_edit_by_command(img: Image.Image, instruction: str) -> tuple[Image.Image, str]:
    """
    Foydalanuvchi yozgan matnli buyruqqa ko'ra rasmni o'zgartiradi.
    """
    text = instruction.lower().strip()

    if any(k in text for k in ["oq-qora", "oq qora", "qora oq", "gray", "grey", "black and white"]):
        return ImageOps.grayscale(img).convert("RGB"), "Oq-qora (kulrang) qilindi"

    if any(k in text for k in ["90", "bur", "aylantir", "rotate"]):
        return img.rotate(-90, expand=True), "90° burildi"

    if any(k in text for k in ["180", "teskar"]):
        return img.rotate(180, expand=True), "180° aylantirildi"

    if any(k in text for k in ["aks", "ko'zgu", "flip", "mirror"]):
        return ImageOps.mirror(img), "Gorizontal aks ettirildi"

    if any(k in text for k in ["xira", "blur", "tuman"]):
        return img.filter(ImageFilter.GaussianBlur(radius=5)), "Xiralashtirildi"

    if any(k in text for k in ["aniq", "sharpen", "keskin"]):
        return img.filter(ImageFilter.SHARPEN), "Aniqligi oshirildi"

    if any(k in text for k in ["yorqin", "ochiq", "bright"]):
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(1.35), "Yorqinligi oshirildi"

    if any(k in text for k in ["qorong'i", "qorongu", "dark", "to'q"]):
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(0.7), "Yorqinligi kamaytirildi"

    if any(k in text for k in ["kontrast", "contrast"]):
        enhancer = ImageEnhance.Contrast(img)
        return enhancer.enhance(1.4), "Kontrast oshirildi"

    if any(k in text for k in ["kichik", "50", "resize", "hajm"]):
        w, h = img.size
        resized = img.resize((max(1, w // 2), max(1, h // 2)), Image.Resampling.LANCZOS)
        return resized, f"O'lchami 50% ga kichraytirildi ({max(1, w // 2)}x{max(1, h // 2)})"

    # Agar aniq kalit so'z topilmasa, yengil yaxshilash/kontrast qo'llaniladi
    enhancer = ImageEnhance.Contrast(img)
    return enhancer.enhance(1.15), "Standart tahrir qo'llanildi"


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        "🎨 <b>Rasm Tahrirlovchi Botga xush kelibsiz!</b>\n\n"
        "1️⃣ Menga biror <b>rasm</b> yuboring.\n"
        "2️⃣ Keyin rasmni qanday o'zgartirish kerakligini yozing (masalan: <i>«oq-qora qil»</i>, "
        "<i>«90 gradus bur»</i>, <i>«yorqinroq qil»</i>, <i>«xiralashtir»</i>, <i>«kichraytir»</i>) "
        "yoki pastdagi <b>inline tugmalardan</b> foydalaning.\n\n"
        "Buyruqlar: /start, /help",
        parse_mode="HTML",
    )


@dp.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "📌 <b>Qo'llab-quvvatlanadigan buyruqlar (matn ko'rinishida):</b>\n"
        "• <i>oq-qora qil</i>\n"
        "• <i>90 gradus bur</i> / <i>180 gradus aylantir</i>\n"
        "• <i>aks ettir</i>\n"
        "• <i>xiralashtir</i> / <i>aniq qil</i>\n"
        "• <i>yorqinroq qil</i> / <i>qorong'iroq qil</i>\n"
        "• <i>kontrast oshir</i>\n"
        "• <i>kichraytir</i> (50%)",
        parse_mode="HTML",
    )


@dp.message(F.photo)
async def handle_photo(message: Message) -> None:
    user_id = message.from_user.id
    photo = message.photo[-1]
    file_path = os.path.join(TEMP_DIR, f"{user_id}_latest.jpg")

    file_info = await bot.get_file(photo.file_id)
    await bot.download_file(file_info.file_path, destination=file_path)
    user_last_photo[user_id] = file_path

    # Agar rasm bilan birga izoh (caption) ham yuborilgan bo'lsa, darhol tahrirlaydi
    if message.caption:
        await process_and_send_edited(message, user_id, message.caption)
    else:
        await message.answer(
            "✅ Rasm qabul qilindi! Uni qanday o'zgartiray? Matn yozing yoki tugmani bosing:",
            reply_markup=editor_kb(),
        )


async def process_and_send_edited(message: Message, user_id: int, instruction: str) -> None:
    src_path = user_last_photo.get(user_id)
    if not src_path or not os.path.exists(src_path):
        await message.answer("⚠️ Avval menga o'zgartirish kerak bo'lgan rasmni yuboring.")
        return

    out_path = os.path.join(TEMP_DIR, f"{user_id}_edited.jpg")

    try:
        with Image.open(src_path) as img:
            rgb_img = img.convert("RGB")
            edited_img, status_text = apply_edit_by_command(rgb_img, instruction)
            edited_img.save(out_path, format="JPEG", quality=92)

        await message.answer_photo(
            photo=FSInputFile(out_path),
            caption=f"✨ <b>Tayyor!</b> ({status_text})\nYana o'zgartirish uchun yozing yoki tugma bosing.",
            parse_mode="HTML",
            reply_markup=editor_kb(),
        )
    except Exception as e:
        await message.answer(f"❌ Rasmni o'zgartirishda xatolik: {str(e)[:200]}")


@dp.callback_query(F.data.startswith("edit:"))
async def cb_edit_button(callback: CallbackQuery) -> None:
    await callback.answer()
    user_id = callback.from_user.id
    action = callback.data.split(":", 1)[1]

    action_map = {
        "bw": "oq-qora qil",
        "rotate": "90 gradus bur",
        "flip": "aks ettir",
        "blur": "xiralashtir",
        "bright": "yorqinroq qil",
        "contrast": "kontrast oshir",
        "resize50": "kichraytir",
    }
    instruction = action_map.get(action, action)
    await process_and_send_edited(callback.message, user_id, instruction)


@dp.message(F.text)
async def handle_text_instruction(message: Message) -> None:
    user_id = message.from_user.id
    await process_and_send_edited(message, user_id, message.text)


async def main() -> None:
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("DIQQAT: BOT_TOKEN o'rniga @BotFather dan olgan tokeningizni kiriting!")
        return
    print("Rasm tahrirlovchi bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())