import asyncio
import os
import random

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)

# ================= CONFIG =================
TOKEN = "9260186946:AAExlaifyawNl_Fmp6zbeVc1ICCsWSl4l7I"
ADMIN_ID = 123456789  # O'zingizning Telegram ID raqamingizni yozing

# ================= MATNLAR (0 - uz, 1 - ru, 2 - en) =================
TIL_TANLASH = (
    "Tilni tanlang / Выберите язык / Choose language",
    "Tilni tanlang / Выберите язык / Choose language",
    "Tilni tanlang / Выберите язык / Choose language",
)

TIL_NOMLARI = ("o'zbekcha", "русский", "English")

TIL_SAQLANDI = (
    "✅ Til: o'zbekcha",
    "✅ Язык: русский",
    "✅ Language: English",
)

ISM_SORASH = (
    "Ismingizni yozing (masalan: Ali Valiyev):",
    "Введите ваше имя (например: Али Валиев):",
    "Enter your name (for example: Ali Valiyev):",
)

XATO_ISM = (
    "❗ Ism faqat harflardan iborat bo'lsin (2-30 ta belgi).",
    "❗ Имя должно содержать только буквы (2-30 символов).",
    "❗ Name must contain only letters (2-30 characters).",
)

SINF_SORASH = (
    "Nechanchi sinfda o'qiysiz?",
    "В каком классе вы учитесь?",
    "What grade are you in?",
)

SINF_QOSHIMCHA = ("-sinf", " класс", "th grade")

TELEFON_SORASH = (
    "Telefon raqamingizni yuboring...",
    "Отправьте ваш номер телефона...",
    "Send your phone number...",
)

TELEFON_TUGMA = (
    "📱 Raqamni yuborish",
    "📱 Отправить номер",
    "📱 Send number",
)

XATO_TELEFON_MATN = (
    "❗ Pastdagi «Raqamni yuborish» tugmasini bosing.",
    "❗ Нажмите кнопку «Отправить номер» внизу.",
    "❗ Please press the «Send number» button below.",
)

XATO_TELEFON_BEGONA = (
    "❗ Faqat o'zingizning telefon raqamingizni yuboring.",
    "❗ Отправьте только свой собственный номер телефона.",
    "❗ Please send only your own phone number.",
)

ROYKHAT_BITDI = (
    "✅ Ro'yxatdan o'tdingiz!",
    "✅ Вы зарегистрированы!",
    "✅ You are registered!",
)

SALOM = ("Assalomu alaykum, {}!", "Здравствуйте, {}!", "Hello, {}!")

TUGMA_JADVAL = ("📅 Dars jadvali", "📅 Расписание", "📅 Timetable")
TUGMA_VAZIFA = ("📝 Uy vazifasi", "📝 Домашнее задание", "📝 Homework")
TUGMA_VIKTORINA = ("🧠 Viktorina", "🧠 Викторина", "🧠 Quiz")
TUGMA_REYTING = ("🏆 Reyting", "🏆 Рейтинг", "🏆 Rating")
TUGMA_KALKULYATOR = ("🧮 Kalkulyator", "🧮 Калькулятор", "🧮 Calculator")
TUGMA_MASLAHATC = ("💡 Kun maslahati", "💡 Совет дня", "💡 Tip of the day")
TUGMA_PROFIL = ("👤 Profil", "👤 Профиль", "👤 Profile")
TUGMA_SOZLAMALAR = ("⚙️ Sozlamalar", "⚙️ Настройки", "⚙️ Settings")
TUGMA_ADMIN = ("✉️ Adminga yozish", "✉️ Написать админу", "✉️ Message admin")
TUGMA_YORDAM = ("ℹ️ Yordam", "ℹ️ Помощь", "ℹ️ Help")

MENYU_TANLASH = ("Bo'limni tanlang:", "Выберите раздел:", "Choose a section:")
BEKOR_QILINDI = ("↩️ Bekor qilindi.", "↩️ Отменено.", "↩️ Cancelled.")

TUSHUNMADIM = (
    "❓ Tushunmadim. Menyudan tanlang yoki /help ni bosing.",
    "❓ Не понял. Выберите из меню или нажмите /help.",
    "❓ I didn't understand. Choose from the menu or press /help.",
)

YORDAM_MATN = (
    "ℹ️ Buyruqlar ro'yxati:\n"
    "/start - Botni boshlash / menyu\n"
    "/til - Tilni o'zgartirish\n"
    "/profil - Profilni ko'rish\n"
    "/bekor - Joriy amalni bekor qilish\n"
    "/help - Yordam",
    "ℹ️ Список команд:\n"
    "/start - Запуск бота / меню\n"
    "/til - Сменить язык\n"
    "/profil - Посмотреть профиль\n"
    "/bekor - Отменить текущее действие\n"
    "/help - Помощь",
    "ℹ️ Commands list:\n"
    "/start - Start bot / menu\n"
    "/til - Change language\n"
    "/profil - View profile\n"
    "/bekor - Cancel current action\n"
    "/help - Help",
)

AVVAL_ROYKHAT = (
    "❗ Avval ro'yxatdan o'ting: /start",
    "❗ Сначала зарегистрируйтесь: /start",
    "❗ Please register first: /start",
)

PROFIL_MATN = (
    "👤 Profil:\nIsm: {}\nSinf: {}\nTelefon: {}\nViktorina rekordi: {}\nTil: {}",
    "👤 Профиль:\nИмя: {}\nКласс: {}\nТелефон: {}\nРекорд викторины: {}\nЯзык: {}",
    "👤 Profile:\nName: {}\nGrade: {}\nPhone: {}\nQuiz record: {}\nLanguage: {}",
)

SOZLAMA_TIL_TUGMA = ("🌐 Tilni o'zgartirish", "🌐 Сменить язык", "🌐 Change language")
SOZLAMA_ISM_TUGMA = ("✏️ Ismni o'zgartirish", "✏️ Изменить имя", "✏️ Change name")
SOZLAMALAR_SARLAVHA = ("⚙️ Sozlamalar:", "⚙️ Настройки:", "⚙️ Settings:")
ISM_OZGARGAN = ("✅ Ism saqlandi: {}", "✅ Имя сохранено: {}", "✅ Name saved: {}")

KUN_NOMLARI = (
    ("Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba"),
    ("Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"),
    ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"),
)

JADVAL_SARLAVHA = (
    "📅 Hafta kunini tanlang:",
    "📅 Выберите день недели:",
    "📅 Choose a day of the week:",
)

JADVAL = (
    ("1. Matematika", "2. Ona tili", "3. Tarix", "4. Informatika"),
    ("1. Fizika", "2. Adabiyot", "3. Ingliz tili", "4. Biologiya"),
    ("1. Kimyo", "2. Ingliz tili", "3. Algebra", "4. Geografiya"),
    ("1. Geometriya", "2. Ona tili", "3. Informatika", "4. Jismoniy tarbiya"),
    ("1. Tarix", "2. Kimyo", "3. Adabiyot", "4. Matematika"),
    ("1. Biologiya", "2. Geografiya", "3. Texnologiya", "4. Tarbiya"),
)

VAZIFA_YOQ = (
    "📝 Hozircha uy vazifasi yo'q.",
    "📝 Пока домашних заданий нет.",
    "📝 No homework yet.",
)

VAZIFA_SARLAVHA = ("📝 Uy vazifalari:\n", "📝 Домашние задания:\n", "📝 Homework:\n")

FAQAT_ADMIN = (
    "❗ Bu buyruq faqat admin uchun.",
    "❗ Эта команда только для админа.",
    "❗ This command is for admin only.",
)

VAZIFA_QOSHILDI = ("✅ Qo'shildi. Jami: {}", "✅ Добавлено. Всего: {}", "✅ Added. Total: {}")

VAZIFA_TOZALANDI = (
    "🗑️ Barcha uy vazifalari tozalandi.",
    "🗑️ Все домашние задания удалены.",
    "🗑️ All homework cleared.",
)

VIKTORINA_QIYINLIK = (
    "🧠 Viktorina darajasini tanlang:",
    "🧠 Выберите сложность викторины:",
    "🧠 Choose quiz difficulty:",
)

OSON_TUGMA = ("🟢 Oson (1-10)", "🟢 Легкий (1-10)", "🟢 Easy (1-10)")
QIYIN_TUGMA = ("🔴 Qiyin (10-50)", "🔴 Сложный (10-50)", "🔴 Hard (10-50)")

SAVOL_MATN = (
    "❓ {}-savol (5 tadan): {} = ?",
    "❓ Вопрос {} (из 5): {} = ?",
    "❓ Question {} (of 5): {} = ?",
)

TOGRI_JAVOB = ("✅ To'g'ri!", "✅ Правильно!", "✅ Correct!")
NOTOGRI_JAVOB = ("❌ Noto'g'ri. Javob: {}", "❌ Неправильно. Ответ: {}", "❌ Incorrect. Answer: {}")
VIKTORINA_TUGADI = ("🏁 Viktorina tugadi! Natija: {}/5", "🏁 Викторина окончена! Результат: {}/5", "🏁 Quiz finished! Score: {}/5")

REYTING_SARLAVHA = ("🏆 Eng yaxshi 5 o'quvchi:\n", "🏆 Топ-5 учеников:\n", "🏆 Top 5 students:\n")
REYTING_BOSH = ("🏆 Hozircha reytingda natijalar yo'q.", "🏆 Пока в рейтинге нет результатов.", "🏆 No rating results yet.")

KALKULYATOR_BOSHLASH = (
    "🧮 Kalkulyator rejimi. Misol yozing (masalan: 12 + 7). Chiqish uchun /bekor yoki menyu tugmasini bosing.",
    "🧮 Режим калькулятора. Напишите пример (например: 12 + 7). Для выхода нажмите /bekor или кнопку меню.",
    "🧮 Calculator mode. Enter an expression (e.g. 12 + 7). Press /bekor or a menu button to exit.",
)

NOLGA_BOLISH = ("❗ Nolga bo'lib bo'lmaydi!", "❗ На ноль делить нельзя!", "❗ Cannot divide by zero!")
XATO_FORMAT = (
    "❗ Shunday yozing: son amal son (masalan: 12 + 7)",
    "❗ Напишите так: число знак число (например: 12 + 7)",
    "❗ Write like this: number operator number (e.g. 12 + 7)",
)

MASLAHATLAr = (
    (
        "💡 Darsni takrorlashni oxirgi kunga qoldirmang — har kuni 20 daqiqa foydali.",
        "💡 Uyqu rejimiga rioya qiling: yaxshi uyqu xotirani mustahkamlaydi.",
        "💡 Tushunmagan mavzuni o'qituvchidan darhol so'rang.",
        "💡 Telefonni dars paytida ovozsiz rejimga qo'ying.",
        "💡 Qiyin masalalarni kichik qismlarga bo'lib yeching.",
    ),
    (
        "💡 Не откладывайте повторение уроков на последний день — полезно по 20 минут каждый день.",
        "💡 Соблюдайте режим сна: хороший сон укрепляет память.",
        "💡 Сразу спрашивайте учителя о непонятной теме.",
        "💡 Переводите телефон в беззвучный режим во время занятий.",
        "💡 Делите сложные задачи на небольшие шаги.",
    ),
    (
        "💡 Don't leave revision for the last day — 20 minutes daily works best.",
        "💡 Keep a steady sleep schedule: good rest strengthens memory.",
        "💡 Ask your teacher right away if a topic isn't clear.",
        "💡 Put your phone on silent during study time.",
        "💡 Break hard problems into smaller steps.",
    ),
)

ADMIN_SORASH = (
    "✉️ Adminga yozmoqchi bo'lgan xabaringizni yozing:",
    "✉️ Напишите сообщение, которое хотите отправить админу:",
    "✉️ Write the message you want to send to the admin:",
)

ADMINGA_YUBORILDI = (
    "✅ Xabaringiz adminga yuborildi!",
    "✅ Ваше сообщение отправлено админу!",
    "✅ Your message has been sent to the admin!",
)

ELON_YAKUN = ("📢 {} kishiga yuborildi.", "📢 Отправлено {} пользователям.", "📢 Sent to {} users.")

# ================= MA'LUMOTLAR TUZILMASI =================
ID = 0
TIL = 1
ISM = 2
SINF = 3
TEL = 4
REKORD = 5

USERS_FILE = "users.txt"
FOYDALANUVCHILAR = []
OYINLAR = []
VAZIFALAR = []


class Royxat(StatesGroup):
    ism = State()
    sinf = State()
    telefon = State()


class IsmOzgartirish(StatesGroup):
    ism = State()


class Kalkulyator(StatesGroup):
    misol = State()


class Adminga(StatesGroup):
    xabar = State()


def fayldan_yuklash():
    if not os.path.exists(USERS_FILE):
        return
    f = open(USERS_FILE, "r", encoding="utf-8")
    for qator in f:
        satr = qator.strip()
        if satr == "":
            continue
        qismlar = satr.split("|")
        if len(qismlar) >= 6:
            FOYDALANUVCHILAR.append(
                [
                    int(qismlar[0]),
                    int(qismlar[1]),
                    qismlar[2],
                    qismlar[3],
                    qismlar[4],
                    int(qismlar[5]),
                ]
            )
    f.close()


def faylga_saqlash():
    f = open(USERS_FILE, "w", encoding="utf-8")
    for u in FOYDALANUVCHILAR:
        f.write(f"{u[ID]}|{u[TIL]}|{u[ISM]}|{u[SINF]}|{u[TEL]}|{u[REKORD]}\n")
    f.close()


def topish(user_id):
    for u in FOYDALANUVCHILAR:
        if u[ID] == user_id:
            return u
    return None


def foydalanuvchi(user_id):
    mavjud = topish(user_id)
    if mavjud is not None:
        return mavjud
    yangi = [user_id, 0, "", "", "", 0]
    FOYDALANUVCHILAR.append(yangi)
    faylga_saqlash()
    return yangi


def royxatdan_otgan(u):
    if u is None:
        return False
    if u[TEL] != "":
        return True
    return False


# ================= KLAVIATURALAR =================
def til_klaviaturasi():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="til_0"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="til_1"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="til_2"),
            ]
        ]
    )


def sinf_klaviaturasi(til):
    qator1 = []
    qator2 = []
    for s in range(5, 12):
        tugma = InlineKeyboardButton(
            text=f"{s}{SINF_QOSHIMCHA[til]}", callback_data=f"sinf_{s}"
        )
        if s <= 8:
            qator1.append(tugma)
        else:
            qator2.append(tugma)
    return InlineKeyboardMarkup(inline_keyboard=[qator1, qator2])


def telefon_klaviaturasi(til):
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=TELEFON_TUGMA[til], request_contact=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def asosiy_menyu(til):
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=TUGMA_JADVAL[til]),
                KeyboardButton(text=TUGMA_VAZIFA[til]),
            ],
            [
                KeyboardButton(text=TUGMA_VIKTORINA[til]),
                KeyboardButton(text=TUGMA_REYTING[til]),
            ],
            [
                KeyboardButton(text=TUGMA_KALKULYATOR[til]),
                KeyboardButton(text=TUGMA_MASLAHATC[til]),
            ],
            [
                KeyboardButton(text=TUGMA_PROFIL[til]),
                KeyboardButton(text=TUGMA_SOZLAMALAR[til]),
            ],
            [
                KeyboardButton(text=TUGMA_ADMIN[til]),
                KeyboardButton(text=TUGMA_YORDAM[til]),
            ],
        ],
        resize_keyboard=True,
    )


def sozlama_klaviaturasi(til):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=SOZLAMA_TIL_TUGMA[til], callback_data="sozlama_til"
                )
            ],
            [
                InlineKeyboardButton(
                    text=SOZLAMA_ISM_TUGMA[til], callback_data="sozlama_ism"
                )
            ],
        ]
    )


def kun_klaviaturasi(til):
    kunlar = KUN_NOMLARI[til]
    qatorlar = []
    for i in range(0, 6, 2):
        qatorlar.append(
            [
                InlineKeyboardButton(text=kunlar[i], callback_data=f"kun_{i}"),
                InlineKeyboardButton(
                    text=kunlar[i + 1], callback_data=f"kun_{i + 1}"
                ),
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


def qiyinlik_klaviaturasi(til):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=OSON_TUGMA[til], callback_data="qiyin_oson"
                ),
                InlineKeyboardButton(
                    text=QIYIN_TUGMA[til], callback_data="qiyin_qiyin"
                ),
            ]
        ]
    )


# ================= YORDAMCHI FUNKSIYALAR =================
def ism_togrimi(matn):
    if matn is None:
        return False
    toza = matn.strip()
    if len(toza) < 2 or len(toza) > 30:
        return False
    if not toza.replace(" ", "").isalpha():
        return False
    return True


def oyin_topish(user_id):
    for g in OYINLAR:
        if g[0] == user_id:
            return g
    return None


def oyin_ochirish(user_id):
    for i in range(len(OYINLAR)):
        if OYINLAR[i][0] == user_id:
            OYINLAR.pop(i)
            return


def savol_yaratish(qiyinlik):
    amal = random.choice(["+", "-", "x"])
    if qiyinlik == "qiyin":
        a = random.randint(10, 50)
        b = random.randint(10, 50)
    else:
        a = random.randint(2, 12)
        b = random.randint(2, 12)

    if amal == "+":
        javob = a + b
    elif amal == "-":
        if a < b:
            a, b = b, a
        javob = a - b
    else:
        javob = a * b

    misol_matni = f"{a} {amal} {b}"
    variantlar = [javob]
    urinish = 0
    while len(variantlar) < 4 and urinish < 100:
        urinish = urinish + 1
        farq = random.randint(-12, 12) if qiyinlik == "qiyin" else random.randint(-6, 6)
        nomzod = javob + farq
        if nomzod not in variantlar:
            variantlar.append(nomzod)
    while len(variantlar) < 4:
        nomzod = javob + len(variantlar) * 2
        if nomzod not in variantlar:
            variantlar.append(nomzod)

    random.shuffle(variantlar)
    return misol_matni, javob, variantlar


def savol_klaviaturasi(variantlar):
    qator1 = []
    qator2 = []
    for i in range(len(variantlar)):
        val = variantlar[i]
        tugma = InlineKeyboardButton(text=str(val), callback_data=f"javob_{val}")
        if i < 2:
            qator1.append(tugma)
        else:
            qator2.append(tugma)
    return InlineKeyboardMarkup(inline_keyboard=[qator1, qator2])


def hisobla_misol(matn):
    qismlar = matn.strip().split()
    if len(qismlar) != 3:
        return None, "FORMAT"
    s1_str, amal, s2_str = qismlar[0], qismlar[1], qismlar[2]
    if amal not in ("+", "-", "*", "/"):
        return None, "FORMAT"
    try:
        s1 = float(s1_str)
        s2 = float(s2_str)
    except ValueError:
        return None, "FORMAT"

    if amal == "+":
        natija = s1 + s2
    elif amal == "-":
        natija = s1 - s2
    elif amal == "*":
        natija = s1 * s2
    else:
        if s2 == 0:
            return None, "ZERO"
        natija = s1 / s2

    if float(natija).is_integer():
        return str(int(natija)), "OK"
    return str(round(natija, 6)), "OK"


# ================= HANDLERLAR =================
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    oyin_ochirish(message.from_user.id)
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    if royxatdan_otgan(u):
        await message.answer(
            f"{SALOM[til].format(u[ISM])}\n{MENYU_TANLASH[til]}",
            reply_markup=asosiy_menyu(til),
        )
    else:
        await message.answer(TIL_TANLASH[0], reply_markup=til_klaviaturasi())


@dp.message(Command("til"))
async def cmd_til(message: Message, state: FSMContext):
    await state.clear()
    foydalanuvchi(message.from_user.id)
    await message.answer(TIL_TANLASH[0], reply_markup=til_klaviaturasi())


@dp.message(Command("help"))
async def cmd_help(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    if royxatdan_otgan(u):
        await message.answer(YORDAM_MATN[til], reply_markup=asosiy_menyu(til))
    else:
        await message.answer(YORDAM_MATN[til])


@dp.message(Command("bekor"))
async def cmd_bekor(message: Message, state: FSMContext):
    await state.clear()
    oyin_ochirish(message.from_user.id)
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    if royxatdan_otgan(u):
        await message.answer(BEKOR_QILINDI[til], reply_markup=asosiy_menyu(til))
    else:
        await message.answer(BEKOR_QILINDI[til], reply_markup=ReplyKeyboardRemove())


@dp.message(Command("profil"))
async def cmd_profil(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    if not royxatdan_otgan(u):
        await message.answer(AVVAL_ROYKHAT[til])
        return
    profil = PROFIL_MATN[til].format(
        u[ISM], u[SINF], u[TEL], u[REKORD], TIL_NOMLARI[til]
    )
    await message.answer(profil, reply_markup=sozlama_klaviaturasi(til))


@dp.message(Command("vazifa"))
async def cmd_vazifa(message: Message, command: CommandObject):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[til])
        return
    if command.args is None or command.args.strip() == "":
        await message.answer("Yozilishi: /vazifa matn")
        return
    VAZIFALAR.append(command.args.strip())
    await message.answer(VAZIFA_QOSHILDI[til].format(len(VAZIFALAR)))


@dp.message(Command("tozala"))
async def cmd_tozala(message: Message):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[til])
        return
    VAZIFALAR.clear()
    await message.answer(VAZIFA_TOZALANDI[til])


@dp.message(Command("statistika"))
async def cmd_statistika(message: Message):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[til])
        return
    jami = len(FOYDALANUVCHILAR)
    royxat_soni = 0
    uz_soni = 0
    ru_soni = 0
    en_soni = 0
    for f_item in FOYDALANUVCHILAR:
        if royxatdan_otgan(f_item):
            royxat_soni = royxat_soni + 1
        if f_item[TIL] == 0:
            uz_soni = uz_soni + 1
        elif f_item[TIL] == 1:
            ru_soni = ru_soni + 1
        else:
            en_soni = en_soni + 1
    await message.answer(
        f"📊 Jami: {jami}, Ro'yxatdan o'tgan: {royxat_soni}, "
        f"UZ {uz_soni} RU {ru_soni} GB {en_soni}, Vazifalar: {len(VAZIFALAR)}"
    )


@dp.message(Command("elon"))
async def cmd_elon(message: Message, command: CommandObject):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[til])
        return
    if command.args is None or command.args.strip() == "":
        await message.answer("Yozilishi: /elon matn")
        return
    matn = command.args.strip()
    yuborildi = 0
    for f_item in FOYDALANUVCHILAR:
        if royxatdan_otgan(f_item):
            try:
                await message.bot.send_message(f_item[ID], matn)
                yuborildi = yuborildi + 1
            except Exception:
                pass
    await message.answer(ELON_YAKUN[til].format(yuborildi))


@dp.callback_query(F.data.startswith("til_"))
async def cb_til(callback: CallbackQuery, state: FSMContext):
    til = int(callback.data.split("_")[1])
    u = foydalanuvchi(callback.from_user.id)
    u[TIL] = til
    faylga_saqlash()
    await callback.answer()
    await callback.message.edit_text(TIL_SAQLANDI[til])

    holat = await state.get_state()
    if holat == IsmOzgartirish.ism.state:
        return

    if royxatdan_otgan(u):
        await callback.message.answer(
            MENYU_TANLASH[til], reply_markup=asosiy_menyu(til)
        )
    else:
        await state.set_state(Royxat.ism)
        await callback.message.answer(ISM_SORASH[til])


@dp.callback_query(F.data.startswith("sinf_"))
async def cb_sinf(callback: CallbackQuery, state: FSMContext):
    sinf_raqam = callback.data.split("_")[1]
    u = foydalanuvchi(callback.from_user.id)
    til = u[TIL]
    u[SINF] = f"{sinf_raqam}{SINF_QOSHIMCHA[til]}"
    faylga_saqlash()
    await callback.answer()
    await state.set_state(Royxat.telefon)
    await callback.message.answer(
        TELEFON_SORASH[til], reply_markup=telefon_klaviaturasi(til)
    )


@dp.callback_query(F.data == "sozlama_til")
async def cb_sozlama_til(callback: CallbackQuery):
    foydalanuvchi(callback.from_user.id)
    await callback.answer()
    await callback.message.answer(TIL_TANLASH[0], reply_markup=til_klaviaturasi())


@dp.callback_query(F.data == "sozlama_ism")
async def cb_sozlama_ism(callback: CallbackQuery, state: FSMContext):
    u = foydalanuvchi(callback.from_user.id)
    til = u[TIL]
    await callback.answer()
    await state.set_state(IsmOzgartirish.ism)
    await callback.message.answer(ISM_SORASH[til])


@dp.callback_query(F.data.startswith("kun_"))
async def cb_kun(callback: CallbackQuery):
    kun_idx = int(callback.data.split("_")[1])
    u = foydalanuvchi(callback.from_user.id)
    til = u[TIL]
    kun_nomi = KUN_NOMLARI[til][kun_idx]
    darslar = JADVAL[kun_idx]
    await callback.answer()
    await callback.message.edit_text(
        f"📅 {kun_nomi}:\n" + "\n".join(darslar),
        reply_markup=kun_klaviaturasi(til),
    )


@dp.callback_query(F.data.startswith("qiyin_"))
async def cb_qiyinlik(callback: CallbackQuery, state: FSMContext):
    qiyinlik = callback.data.split("_")[1]
    u = foydalanuvchi(callback.from_user.id)
    til = u[TIL]
    await callback.answer()
    await state.update_data(qiyinlik=qiyinlik, savol_raqami=1, ball=0)
    oyin_ochirish(callback.from_user.id)
    misol_matni, javob, variantlar = savol_yaratish(qiyinlik)
    OYINLAR.append([callback.from_user.id, 1, 0, javob])
    await callback.message.edit_text(
        SAVOL_MATN[til].format(1, misol_matni),
        reply_markup=savol_klaviaturasi(variantlar),
    )


@dp.callback_query(F.data.startswith("javob_"))
async def cb_javob(callback: CallbackQuery, state: FSMContext):
    javob_son = int(callback.data.split("_")[1])
    u = foydalanuvchi(callback.from_user.id)
    til = u[TIL]
    oyin = oyin_topish(callback.from_user.id)
    if oyin is None:
        await callback.answer()
        return

    await callback.answer()
    savol_raqami = oyin[1]
    togri_javob = oyin[3]

    data = await state.get_data()
    ball = data.get("ball", 0)
    qiyinlik = data.get("qiyinlik", "oson")

    if javob_son == togri_javob:
        ball = ball + 1
        natija_satr = TOGRI_JAVOB[til]
    else:
        natija_satr = NOTOGRI_JAVOB[til].format(togri_javob)

    eski_matn = callback.message.text or ""
    await callback.message.edit_text(f"{eski_matn}\n{natija_satr}")

    if savol_raqami < 5:
        keyingi_raqam = savol_raqami + 1
        await state.update_data(ball=ball, savol_raqami=keyingi_raqam)
        misol_matni, yangi_javob, variantlar = savol_yaratish(qiyinlik)
        oyin[1] = keyingi_raqam
        oyin[2] = ball
        oyin[3] = yangi_javob
        await callback.message.answer(
            SAVOL_MATN[til].format(keyingi_raqam, misol_matni),
            reply_markup=savol_klaviaturasi(variantlar),
        )
    else:
        oyin_ochirish(callback.from_user.id)
        await state.clear()
        if ball > u[REKORD]:
            u[REKORD] = ball
            faylga_saqlash()
        await callback.message.answer(
            VIKTORINA_TUGADI[til].format(ball),
            reply_markup=asosiy_menyu(til),
        )


@dp.message(Royxat.ism, F.text)
async def holat_royxat_ism(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    if not ism_togrimi(message.text):
        await message.answer(XATO_ISM[til])
        return
    u[ISM] = message.text.strip()
    faylga_saqlash()
    await state.set_state(Royxat.sinf)
    await message.answer(SINF_SORASH[til], reply_markup=sinf_klaviaturasi(til))


@dp.message(Royxat.ism)
async def holat_royxat_ism_xato(message: Message):
    u = foydalanuvchi(message.from_user.id)
    await message.answer(XATO_ISM[u[TIL]])


@dp.message(Royxat.telefon, F.contact)
async def holat_royxat_telefon(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    kontakt = message.contact
    if kontakt.user_id is not None and kontakt.user_id != message.from_user.id:
        await message.answer(
            XATO_TELEFON_BEGONA[til], reply_markup=telefon_klaviaturasi(til)
        )
        return
    u[TEL] = kontakt.phone_number
    faylga_saqlash()
    await state.clear()
    await message.answer(
        f"{ROYKHAT_BITDI[til]}\n{SALOM[til].format(u[ISM])}",
        reply_markup=asosiy_menyu(til),
    )


@dp.message(Royxat.telefon)
async def holat_royxat_telefon_xato(message: Message):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    await message.answer(
        XATO_TELEFON_MATN[til], reply_markup=telefon_klaviaturasi(til)
    )


@dp.message(IsmOzgartirish.ism, F.text)
async def holat_ism_ozgartirish(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    if not ism_togrimi(message.text):
        await message.answer(XATO_ISM[til])
        return
    yangi_ism = message.text.strip()
    u[ISM] = yangi_ism
    faylga_saqlash()
    await state.clear()
    await message.answer(
        ISM_OZGARGAN[til].format(yangi_ism), reply_markup=asosiy_menyu(til)
    )


@dp.message(IsmOzgartirish.ism)
async def holat_ism_ozgartirish_xato(message: Message):
    u = foydalanuvchi(message.from_user.id)
    await message.answer(XATO_ISM[u[TIL]])


@dp.message(Adminga.xabar, F.text)
async def holat_adminga_xabar(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    xabar_matni = message.text.strip()
    await state.clear()
    admin_xabari = (
        f"Adminga: {u[ISM]} ({u[SINF]}, id {message.from_user.id}): {xabar_matni}"
    )
    try:
        await message.bot.send_message(ADMIN_ID, admin_xabari)
    except Exception:
        pass
    await message.answer(ADMINGA_YUBORILDI[til], reply_markup=asosiy_menyu(til))


@dp.message(Kalkulyator.misol, F.text)
async def holat_kalkulyator(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]
    matn = message.text.strip()

    menyu_tugmalari = (
        TUGMA_JADVAL
        + TUGMA_VAZIFA
        + TUGMA_VIKTORINA
        + TUGMA_REYTING
        + TUGMA_KALKULYATOR
        + TUGMA_MASLAHATC
        + TUGMA_PROFIL
        + TUGMA_SOZLAMALAR
        + TUGMA_ADMIN
        + TUGMA_YORDAM
    )
    if matn in menyu_tugmalari:
        await state.clear()
        await menyu_tanlov_bajar(message, matn)
        return

    natija, holat_kodi = hisobla_misol(matn)
    if holat_kodi == "OK":
        await message.answer(f"🧮 {matn} = {natija}")
    elif holat_kodi == "ZERO":
        await message.answer(NOLGA_BOLISH[til])
    else:
        await message.answer(XATO_FORMAT[til])


async def menyu_tanlov_bajar(message: Message, matn: str):
    u = foydalanuvchi(message.from_user.id)
    til = u[TIL]

    if matn in TUGMA_JADVAL:
        await message.answer(
            JADVAL_SARLAVHA[til], reply_markup=kun_klaviaturasi(til)
        )
    elif matn in TUGMA_VAZIFA:
        if len(VAZIFALAR) == 0:
            await message.answer(VAZIFA_YOQ[til])
        else:
            satrlar = [VAZIFA_SARLAVHA[til]]
            for i in range(len(VAZIFALAR)):
                satrlar.append(f"{i + 1}. {VAZIFALAR[i]}")
            await message.answer("\n".join(satrlar))
    elif matn in TUGMA_VIKTORINA:
        if not royxatdan_otgan(u):
            await message.answer(AVVAL_ROYKHAT[til])
            return
        await message.answer(
            VIKTORINA_QIYINLIK[til], reply_markup=qiyinlik_klaviaturasi(til)
        )
    elif matn in TUGMA_REYTING:
        nomzodlar = []
        for f_item in FOYDALANUVCHILAR:
            if royxatdan_otgan(f_item) and f_item[REKORD] > 0:
                nomzodlar.append([f_item[ISM], f_item[SINF], f_item[REKORD]])
        if len(nomzodlar) == 0:
            await message.answer(REYTING_BOSH[til])
            return
        top5 = []
        while len(top5) < 5 and len(nomzodlar) > 0:
            eng_katta_idx = 0
            for idx in range(1, len(nomzodlar)):
                if nomzodlar[idx][2] > nomzodlar[eng_katta_idx][2]:
                    eng_katta_idx = idx
            top5.append(nomzodlar.pop(eng_katta_idx))
        satrlar = [REYTING_SARLAVHA[til]]
        for idx in range(len(top5)):
            item = top5[idx]
            satrlar.append(f"{idx + 1}. {item[0]} ({item[1]}) — {item[2]}")
        await message.answer("\n".join(satrlar))
    elif matn in TUGMA_KALKULYATOR:
        if not royxatdan_otgan(u):
            await message.answer(AVVAL_ROYKHAT[til])
            return
        await dp.fsm.get_context(
            message.bot, message.chat.id, message.from_user.id
        ).set_state(Kalkulyator.misol)
        await message.answer(KALKULYATOR_BOSHLASH[til])
    elif matn in TUGMA_MASLAHATC:
        await message.answer(random.choice(MASLAHATLAr[til]))
    elif matn in TUGMA_PROFIL:
        if not royxatdan_otgan(u):
            await message.answer(AVVAL_ROYKHAT[til])
            return
        profil = PROFIL_MATN[til].format(
            u[ISM], u[SINF], u[TEL], u[REKORD], TIL_NOMLARI[til]
        )
        await message.answer(profil, reply_markup=sozlama_klaviaturasi(til))
    elif matn in TUGMA_SOZLAMALAR:
        if not royxatdan_otgan(u):
            await message.answer(AVVAL_ROYKHAT[til])
            return
        await message.answer(
            SOZLAMALAR_SARLAVHA[til], reply_markup=sozlama_klaviaturasi(til)
        )
    elif matn in TUGMA_ADMIN:
        if not royxatdan_otgan(u):
            await message.answer(AVVAL_ROYKHAT[til])
            return
        await dp.fsm.get_context(
            message.bot, message.chat.id, message.from_user.id
        ).set_state(Adminga.xabar)
        await message.answer(ADMIN_SORASH[til])
    elif matn in TUGMA_YORDAM:
        await message.answer(YORDAM_MATN[til])


@dp.message(F.text)
async def matn_handler(message: Message):
    barcha_tugmalar = (
        TUGMA_JADVAL
        + TUGMA_VAZIFA
        + TUGMA_VIKTORINA
        + TUGMA_REYTING
        + TUGMA_KALKULYATOR
        + TUGMA_MASLAHATC
        + TUGMA_PROFIL
        + TUGMA_SOZLAMALAR
        + TUGMA_ADMIN
        + TUGMA_YORDAM
    )
    if message.text in barcha_tugmalar:
        await menyu_tanlov_bajar(message, message.text)
        return
    u = foydalanuvchi(message.from_user.id)
    await message.answer(TUSHUNMADIM[u[TIL]])


@dp.message()
async def boshqa_xabar(message: Message):
    u = foydalanuvchi(message.from_user.id)
    await message.answer(TUSHUNMADIM[u[TIL]])


async def main():
    fayldan_yuklash()
    bot = Bot(token=TOKEN)
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Botni boshlash / Start"),
            BotCommand(command="til", description="Tilni o'zgartirish / Language"),
            BotCommand(command="profil", description="Profil / Profile"),
            BotCommand(command="bekor", description="Bekor qilish / Cancel"),
            BotCommand(command="help", description="Yordam / Help"),
        ]
    )
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())