import asyncio
import logging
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

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

# @BotFather dan olingan tokenni shu yerga qo'ying:
BOT_TOKEN = "8806341988:AAH8cMnPrDP5zDMQkF4yFy_x6WxD2KT-O-g"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# -------------------- UNIVERSITETLAR BAZASI (3 GURUH) --------------------
UNI_GROUPS: dict[str, dict] = {
    "u1": {
        "title": "1️⃣ Eng mashhur universitetlar (deyarli hamma biladigan)",
        "universities": [
            "Harvard University",
            "MIT",
            "Oxford University",
            "TATU (TUIT)",
            "O'zMU (NUUz)",
        ],
    },
    "u2": {
        "title": "2️⃣ O'rtacha mashhur universitetlar (ko'p emas, kam ham emas)",
        "universities": [
            "KAIST",
            "TU Munich",
            "INHA University in Tashkent",
            "WIUT (Westminster)",
            "SamDU (Samarkand State University)",
        ],
    },
    "u3": {
        "title": "3️⃣ Deyarli bilishmaydigan / ixtisoslashgan universitetlar",
        "universities": [
            "Olin College of Engineering",
            "Minerva University",
            "Deep Springs College",
            "Jacobs University (Constructor)",
            "New Uzbekistan University",
        ],
    },
}

UNIVERSITIES_INFO: dict[str, dict] = {
    "Harvard University": {
        "year": "1636-yil",
        "location": "Kembrij, Massachusets, AQSh",
        "type": "Xususiy tadqiqot universiteti (Ivy League)",
        "ranking": "Jahon TOP-5",
        "tuition": "Yiliga ~$56,000 (100% gacha moliyaviy yordam mavjud)",
        "programs": [
            "Kompyuter fanlari (Computer Science)",
            "Huquqshunoslik (Harvard Law)",
            "Biznes va Menejment (Harvard Business)",
            "Tibbiyot va Biotexnologiya",
            "Iqtisodiyot va Siyosatshunoslik",
        ],
        "desc": "AQShdagi eng qadimiy va dunyodagi eng nufuzli oliygohlardan biri.",
    },
    "MIT": {
        "year": "1861-yil",
        "location": "Kembrij, Massachusets, AQSh",
        "type": "Xususiy texnologiya va tadqiqot instituti",
        "ranking": "Jahon #1 (QS reytingi)",
        "tuition": "Yiliga ~$60,000 (ehtiyojga qarab to'liq grant bor)",
        "programs": [
            "Sun'iy intellekt va Kompyuter muhandisligi",
            "Aerokosmik muhandislik",
            "Robototexnika va Mexanika",
            "Fizika va Matematika",
            "Kvant texnologiyalari",
        ],
        "desc": "Muhandislik, IT va innovatsiyalar bo'yicha dunyoda yetakchi oliygoh.",
    },
    "Oxford University": {
        "year": "1096-yil",
        "location": "Oksford, Buyuk Britaniya",
        "type": "Davlat kollejlar tizimidagi universitet",
        "ranking": "Jahon TOP-3",
        "tuition": "Xalqaro talabalar uchun £33,000–£48,000",
        "programs": [
            "Falsafa, Siyosat va Iqtisodiyot (PPE)",
            "Tibbiyot fanlari",
            "Matematika va Kompyuter fanlari",
            "Xalqaro huquq",
            "Tarix va Adabiyot",
        ],
        "desc": "Ingliz tilida so'zlashuvchi dunyodagi eng qadimiy universitet.",
    },
    "TATU (TUIT)": {
        "year": "1955-yil",
        "location": "Toshkent, O'zbekiston (hududiy filiallari bor)",
        "type": "Davlat oliy ta'lim muassasasi",
        "ranking": "O'zbekistondagi yetakchi IT universiteti",
        "tuition": "Davlat granti va to'lov-kontrakt asosida",
        "programs": [
            "Dasturiy injiniring",
            "Kompyuter injiniringi",
            "Kiberxavfsizlik",
            "Telekommunikatsiya texnologiyalari",
            "Sun'iy intellekt",
        ],
        "desc": "Muhammad al-Xorazmiy nomidagi Toshkent axborot texnologiyalari universiteti.",
    },
    "O'zMU (NUUz)": {
        "year": "1918-yil",
        "location": "Toshkent, O'zbekiston",
        "type": "Milliy davlat universiteti",
        "ranking": "O'zbekiston TOP-3",
        "tuition": "Davlat granti va to'lov-kontrakt asosida",
        "programs": [
            "Amaliy matematika va intellektual texnologiyalar",
            "Biologiya va Biotexnologiya",
            "Kimyo va Fizika",
            "Iqtisodiyot va Jurnalistika",
            "Xorijiy filologiya",
        ],
        "desc": "Mirzo Ulug'bek nomidagi O'zbekiston Milliy universiteti — mamlakatdagi ilk universitet.",
    },
    "KAIST": {
        "year": "1971-yil",
        "location": "Dejon, Janubiy Koreya",
        "type": "Davlat tadqiqot universiteti",
        "ranking": "Osiyo TOP-10 / Jahon TOP-60",
        "tuition": "Ko'pchilik xalqaro talabalar uchun 100% stipendiya va bepul ta'lim",
        "programs": [
            "Elektr va elektronika muhandisligi",
            "Kompyuter fanlari",
            "Biomuhadislik va Miya fanlari",
            "Sanoat dizayni",
            "Yadro va kvant muhandisligi",
        ],
        "desc": "Janubiy Koreyaning eng kuchli texnologik tadqiqot universiteti.",
    },
    "TU Munich": {
        "year": "1868-yil",
        "location": "Myunxen, Germaniya",
        "type": "Davlat texnika universiteti",
        "ranking": "Germaniya #1 / Jahon TOP-30",
        "tuition": "Semestr to'lovi juda arzon (yoki xalqaro talabalar uchun maxsus tarif/stipendiya)",
        "programs": [
            "Informatika (Computer Science)",
            "Mashinasozlik muhandisligi",
            "Aviatsiya va kosmonavtika",
            "Menejment va Texnologiya",
            "Biotexnologiya",
        ],
        "desc": "Yevropadagi eng kuchli muhandislik va texnika universitetlaridan biri.",
    },
    "INHA University in Tashkent": {
        "year": "2014-yil",
        "location": "Toshkent, O'zbekiston",
        "type": "Xalqaro universitet (Janubiy Koreya filiali)",
        "ranking": "O'zbekistondagi nufuzli xalqaro IT/Biznes oliygohi",
        "tuition": "Kontrakt asosida (kirish imtihoni natijasiga ko'ra grantlar bor)",
        "programs": [
            "Kompyuter va axborot injiniringi (SOCIE)",
            "Logistika (SOL)",
            "Biznes boshqaruvi",
            "Raqamli iqtisodiyot",
        ],
        "desc": "Ingliz tilida o'qitiladigan va Janubiy Koreya diplomini beruvchi oliygoh.",
    },
    "WIUT (Westminster)": {
        "year": "2002-yil",
        "location": "Toshkent, O'zbekiston",
        "type": "Xalqaro universitet (Buyuk Britaniya hamkorligida)",
        "ranking": "O'zbekistondagi yetakchi xalqaro biznes/huquq oliygohi",
        "tuition": "Kontrakt va ichki grantlar asosida",
        "programs": [
            "Biznes boshqaruvi (Business Management)",
            "Iqtisodiyot va Moliya",
            "Tijorat huquqi (Commercial Law)",
            "Biznes axborot tizimlari (BIS)",
        ],
        "desc": "Toshkent xalqaro Vestminster universiteti — Britaniya standartidagi ta'lim.",
    },
    "SamDU (Samarkand State University)": {
        "year": "1927-yil",
        "location": "Samarqand, O'zbekiston",
        "type": "Davlat universiteti",
        "ranking": "O'zbekiston TOP-5",
        "tuition": "Davlat granti va kontrakt asosida",
        "programs": [
            "Intellektual tizimlar va kompyuter texnologiyalari",
            "Biokimyo va Ekologiya",
            "Matematika va Mexanika",
            "Tarix, Filologiya va Psixologiya",
            "Agrobiotexnologiya",
        ],
        "desc": "Sharof Rashidov nomidagi Samarqand davlat universiteti.",
    },
    "Olin College of Engineering": {
        "year": "1997-yil",
        "location": "Nidhem, Massachusets, AQSh",
        "type": "Xususiy muhandislik kolleji",
        "ranking": "AQShning eng yaxshi bakalavr muhandislik maktablari TOP-5",
        "tuition": "Barcha qabul qilingan talabalarga 50% gacha avtomatik stipendiya",
        "programs": [
            "Elektrotexnika va Kompyuter muhandisligi",
            "Mexanika muhandisligi",
            "Robototexnika",
            "Muhandislik dizayni",
        ],
        "desc": "Faqat 400 ga yaqin talaba o'qiydigan, amaliy loyihalarga asoslangan noyob muhandislik oliygohi.",
    },
    "Minerva University": {
        "year": "2012-yil",
        "location": "San-Fransisko (va 7 ta dunyo shahrida aylanma ta'lim)",
        "type": "Xususiy innovatsion universitet",
        "ranking": "Dunyodagi eng innovatsion universitetlar reytingi yetakchisi",
        "tuition": "Yiliga ~$18,000 + moliyaviy yordam",
        "programs": [
            "Hisoblash fanlari (Computational Sciences)",
            "Biznes va Tadbirkorlik",
            "Tabiiy fanlar",
            "Ijtimoiy fanlar",
            "San'at va Gumanitar fanlar",
        ],
        "desc": "Talabalar 4 yil davomida 7 ta mamlakatda (AQSh, Koreya, Hindiston, Germaniya va b.) yashab o'qiydi.",
    },
    "Deep Springs College": {
        "year": "1917-yil",
        "location": "Kaliforniya cho'li, AQSh",
        "type": "Xususiy 2 yillik liberal san'at kolleji",
        "ranking": "AQShdagi eng selektiv (qabul darajasi ~5%) kichik kollej",
        "tuition": "100% BEPUL (o'qish, yotoqxona va ovqatlanish to'liq qoplanadi)",
        "programs": [
            "Gumanitar va Ijtimoiy fanlar",
            "Tabiiy fanlar va Matematika",
            "Qishloq xo'jaligi va Ranch boshqaruvi",
        ],
        "desc": "Atigi 26–30 nafar talaba o'qiydigan, fermada mehnat va akademik o'qishni birlashtirgan noyob kollej.",
    },
    "Jacobs University (Constructor)": {
        "year": "2001-yil",
        "location": "Bremen, Germaniya",
        "type": "Xususiy xalqaro universitet",
        "ranking": "Yevropadagi eng baynalmilal kichik universitetlardan biri",
        "tuition": "Yiliga €20,000 (stipendiya va grantlar mavjud)",
        "programs": [
            "Kompyuter fanlari va Dasturiy injiniring",
            "Robototexnika va Intellektual tizimlar",
            "Biokimyo va Hujayra biologiyasi",
            "Xalqaro biznes boshqaruvi",
        ],
        "desc": "Germaniyada joylashgan, darslar to'liq ingliz tilida o'tiladigan kampuslar universiteti.",
    },
    "New Uzbekistan University": {
        "year": "2021-yil",
        "location": "Toshkent, O'zbekiston",
        "type": "Davlat tadqiqot universiteti (TUM bilan hamkorlikda)",
        "ranking": "O'zbekistonning yangi avlod xalqaro standartdagi oliygohi",
        "tuition": "Davlat granti va kontrakt asosida",
        "programs": [
            "Dasturiy ta'minot muhandisligi",
            "Sun'iy intellekt va Robototexnika",
            "Kimyo va Materialshunoslik muhandisligi",
            "Sanoat boshqaruvi (Industrial Management)",
            "Amaliy matematika",
        ],
        "desc": "Yangi O'zbekiston universiteti — Myunxen texnika universiteti bilan hamkorlikda tashkil etilgan.",
    },
}


# -------------------- TUGMALAR VA FORMATLASH --------------------
def groups_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="1️⃣ Eng mashhur universitetlar", callback_data="ugrp:u1")],
            [InlineKeyboardButton(text="2️⃣ O'rtacha mashhur universitetlar", callback_data="ugrp:u2")],
            [InlineKeyboardButton(text="3️⃣ Deyarli bilishmaydigan universitetlar", callback_data="ugrp:u3")],
        ]
    )


def universities_kb(group_key: str) -> InlineKeyboardMarkup:
    unis = UNI_GROUPS[group_key]["universities"]
    rows = []
    for idx, uni_name in enumerate(unis):
        rows.append(
            [InlineKeyboardButton(text=f"🎓 {uni_name}", callback_data=f"uni:{group_key}:{idx}")]
        )
    rows.append([InlineKeyboardButton(text="⬅️ Guruhlarga qaytish", callback_data="back_ugroups")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def format_university_card(uni_name: str, info: dict) -> str:
    programs_text = "\n".join(f"   • {p}" for p in info["programs"])
    return (
        f"🎓 <b>{uni_name}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📅 <b>Tashkil etilgan yili:</b> {info['year']}\n"
        f"📍 <b>Joylashuvi:</b> {info['location']}\n"
        f"🏛 <b>Turi:</b> {info['type']}\n"
        f"🏆 <b>Reytingi:</b> {info['ranking']}\n"
        f"💰 <b>To'lov / Grant:</b> {info['tuition']}\n\n"
        f"📚 <b>Asosiy yo'nalishlari:</b>\n{programs_text}\n\n"
        f"📝 <b>Qisqacha ma'lumot:</b> {info['desc']}\n\n"
        f"<i>Boshqa universitet haqida bilish uchun nomini yozing yoki menyudan tanlang!</i>"
    )


def find_university(query: str) -> tuple[str, dict] | None:
    q = query.strip().lower()
    if not q:
        return None
    for uni_name, info in UNIVERSITIES_INFO.items():
        if q == uni_name.lower() or q in uni_name.lower():
            return uni_name, info
    return None


# -------------------- HANDLERLAR --------------------
@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    text = (
        "🎓 <b>Universitetlar Ma'lumotnoma Boti</b>\n\n"
        "Quyidagi <b>3 ta bo'limdan</b> birini tanlang:\n\n"
        "<b>1️⃣ Eng mashhur universitetlar</b> — dunyo va yurtimizdagi eng taniqli oliygohlar.\n"
        "<b>2️⃣ O'rtacha mashhur universitetlar</b> — kuchli, ammo ko'pchilikka uncha tanish bo'lmaganlar.\n"
        "<b>3️⃣ Deyarli bilishmaydigan universitetlar</b> — maxsus va noyob oliygohlar.\n\n"
        "Universitetni tanlang yoki o'zingiz xohlagan universitet nomini yozib yuboring!"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=groups_kb())


@dp.callback_query(F.data == "back_ugroups")
async def cb_back_ugroups(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(
        "🏠 <b>3 ta universitetlar guruhi:</b>\nKerakli bo'limni tanlang:",
        parse_mode="HTML",
        reply_markup=groups_kb(),
    )


@dp.callback_query(F.data.startswith("ugrp:"))
async def cb_select_group(callback: CallbackQuery) -> None:
    await callback.answer()
    group_key = callback.data.split(":", 1)[1]
    group = UNI_GROUPS.get(group_key)
    if not group:
        await callback.message.answer("Bo'lim topilmadi.", reply_markup=groups_kb())
        return

    await callback.message.answer(
        f"<b>{group['title']}</b>\n\nUniversitetlardan birini tanlang:",
        parse_mode="HTML",
        reply_markup=universities_kb(group_key),
    )


@dp.callback_query(F.data.startswith("uni:"))
async def cb_select_university(callback: CallbackQuery) -> None:
    await callback.answer()
    _, group_key, idx_str = callback.data.split(":", 2)
    group = UNI_GROUPS.get(group_key)
    idx = int(idx_str)

    if not group or idx < 0 or idx >= len(group["universities"]):
        await callback.message.answer("Universitet topilmadi.")
        return

    uni_name = group["universities"][idx]
    info = UNIVERSITIES_INFO.get(uni_name)
    if not info:
        await callback.message.answer("Ma'lumot topilmadi.")
        return

    back_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Ro'yxatga qaytish", callback_data=f"ugrp:{group_key}")],
            [InlineKeyboardButton(text="🏠 Asosiy bo'limlar", callback_data="back_ugroups")],
        ]
    )
    await callback.message.answer(
        format_university_card(uni_name, info),
        parse_mode="HTML",
        reply_markup=back_kb,
    )


@dp.message(F.text)
async def handle_university_search(message: Message) -> None:
    query = message.text.strip()
    found = find_university(query)

    if found:
        uni_name, info = found
        await message.answer(
            format_university_card(uni_name, info),
            parse_mode="HTML",
            reply_markup=groups_kb(),
        )
    else:
        await message.answer(
            f"❌ <b>«{query}»</b> bo'yicha ma'lumot topilmadi.\n"
            "Iltimos, /start bosing va bo'limlardan tanlang yoki universitet nomini yozing (masalan: <i>MIT</i>, <i>Harvard</i>, <i>TATU</i>, <i>KAIST</i>, <i>SamDU</i>).",
            parse_mode="HTML",
            reply_markup=groups_kb(),
        )


async def main() -> None:
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("DIQQAT: BOT_TOKEN o'rniga @BotFather dan olgan tokeningizni kiriting!")
        return
    print("Universitetlar boti ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())