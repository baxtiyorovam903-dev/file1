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
BOT_TOKEN = "9138106296:AAG7XKr4A0AWi5oIiLGVOhjGNbr4o6nsAHE"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

user_selected_brand: dict[int, str] = {}

BRAND_GROUPS: dict[str, dict] = {
    "g1": {
        "title": "1️⃣ Eng mashhur mashina markalari (deyarli hamma biladigan)",
        "brands": ["Toyota", "BMW", "Mercedes-Benz", "Chevrolet"],
    },
    "g2": {
        "title": "2️⃣ O'rtacha mashhur markalar (ko'p emas, kam ham emas)",
        "brands": ["Mazda", "Subaru", "Peugeot", "Seat"],
    },
    "g3": {
        "title": "3️⃣ Deyarli bilishmaydigan / kam uchraydigan markalar",
        "brands": ["Rimac", "Koenigsegg", "Gumpert", "Spyker"],
    },
}

CAR_MODELS: dict[str, list[dict]] = {
    "Toyota": [
        {
            "name": "Camry XV80",
            "year": "2024–2026",
            "type": "Sedan",
            "hp": "204–225 ot kuchi",
            "engine": "2.5L Gibrid",
            "origin": "Yaponiya / Xitoy",
            "gearbox": "eCVT",
            "desc": "Qulaylik va tejamkorligi bilan mashhur biznes-klass sedani.",
        },
        {
            "name": "RAV4 XA50",
            "year": "2019–2026",
            "type": "Krossover (SUV)",
            "hp": "173–219 ot kuchi",
            "engine": "2.0L Benzin / 2.5L Gibrid",
            "origin": "Yaponiya",
            "gearbox": "CVT / 8-pog'onali avtomat",
            "desc": "Dunyodagi eng ko'p sotiladigan krossoverlardan biri.",
        },
        {
            "name": "Land Cruiser 300",
            "year": "2021–2026",
            "type": "Yo'ltanlamas (SUV)",
            "hp": "409 ot kuchi",
            "engine": "3.4L V6 Twin-Turbo",
            "origin": "Yaponiya",
            "gearbox": "10-pog'onali avtomat",
            "desc": "Og'ir yo'llar va uzoq safarlar uchun kuchli ramali yo'ltanlamas.",
        },
        {
            "name": "Corolla E210",
            "year": "2019–2026",
            "type": "Sedan / Universal",
            "hp": "121–170 ot kuchi",
            "engine": "1.6L–2.0L",
            "origin": "Yaponiya / Turkiya",
            "gearbox": "CVT / 6-pog'onali mexanika",
            "desc": "Ishonchliligi bilan tanilgan kundalik ixcham avtomobil.",
        },
        {
            "name": "Supra GR (A90)",
            "year": "2019–2026",
            "type": "Sport kupe",
            "hp": "258–382 ot kuchi",
            "engine": "2.0L / 3.0L Turbo",
            "origin": "Avstriya (Graz)",
            "gearbox": "8-pog'onali avtomat / 6-MT",
            "desc": "Orqa privodli tezkor sport kupe.",
        },
        {
            "name": "Hilux AN120",
            "year": "2015–2026",
            "type": "Pikap",
            "hp": "150–204 ot kuchi",
            "engine": "2.4L / 2.8L Dizel",
            "origin": "Tailand / JAR",
            "gearbox": "6-pog'onali avtomat/mexanika",
            "desc": "Chidamli va yuk tashishga moslashgan pikap.",
        },
        {
            "name": "Highlander XU70",
            "year": "2020–2026",
            "type": "Krossover (SUV)",
            "hp": "243–269 ot kuchi",
            "engine": "2.4L Turbo / 2.5L Gibrid",
            "origin": "AQSh / Yaponiya",
            "gearbox": "8-pog'onali avtomat / eCVT",
            "desc": "Oilaviy, keng 3 qator o'rindiqli krossover.",
        },
        {
            "name": "Prius XW60",
            "year": "2023–2026",
            "type": "Liftbek / Gibrid",
            "hp": "196–223 ot kuchi",
            "engine": "2.0L Plug-in Gibrid",
            "origin": "Yaponiya",
            "gearbox": "eCVT",
            "desc": "Yoqilg'ini juda kam sarflaydigan zamonaviy gibrid.",
        },
        {
            "name": "Yaris GR",
            "year": "2020–2026",
            "type": "Xetchbek (Hot-hatch)",
            "hp": "272–304 ot kuchi",
            "engine": "1.6L 3-silindrli Turbo",
            "origin": "Yaponiya",
            "gearbox": "6-MT / 8-pog'onali avtomat",
            "desc": "Ralli ruhidagi ixcham va juda chaqqon sport xetchbek.",
        },
        {
            "name": "bZ4X",
            "year": "2022–2026",
            "type": "Elektromobil (SUV)",
            "hp": "201–215 ot kuchi",
            "engine": "Elektr motor (71.4 kVt·soat)",
            "origin": "Yaponiya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Toyota'ning to'liq elektr krossoveri.",
        },
    ],
    "BMW": [
        {
            "name": "BMW M5 (G90)",
            "year": "2024–2026",
            "type": "Sport sedan",
            "hp": "727 ot kuchi",
            "engine": "4.4L V8 Plug-in Gibrid",
            "origin": "Germaniya (Dingolfing)",
            "gearbox": "8-pog'onali M Steptronic",
            "desc": "Gibrid texnologiyali o'ta kuchli biznes sport sedani.",
        },
        {
            "name": "BMW X5 (G05 LCI)",
            "year": "2023–2026",
            "type": "Krossover (SUV)",
            "hp": "286–617 ot kuchi",
            "engine": "3.0L / 4.4L Mild-Hybrid",
            "origin": "AQSh (Spartanburg)",
            "gearbox": "8-pog'onali avtomat",
            "desc": "Premium klassdagi dinamik va qulay krossover.",
        },
        {
            "name": "BMW 3 Series (G20 LCI)",
            "year": "2022–2026",
            "type": "Sedan / Universal",
            "hp": "184–510 ot kuchi",
            "engine": "2.0L / 3.0L Turbo",
            "origin": "Germaniya / Meksika",
            "gearbox": "8-pog'onali avtomat",
            "desc": "Boshqaruv aniqligi bilan mashhur sport sedan.",
        },
        {
            "name": "BMW X7 (G07 LCI)",
            "year": "2022–2026",
            "type": "Katta SUV",
            "hp": "352–640 ot kuchi",
            "engine": "3.0L / 4.4L V8",
            "origin": "AQSh",
            "gearbox": "8-pog'onali avtomat",
            "desc": "Eng hashamatli va katta 3 qatorli BMW krossoveri.",
        },
        {
            "name": "BMW M3 (G80)",
            "year": "2021–2026",
            "type": "Sport sedan",
            "hp": "480–550 ot kuchi",
            "engine": "3.0L Inline-6 Twin-Turbo",
            "origin": "Germaniya (Myunxen)",
            "gearbox": "6-MT / 8-pog'onali M",
            "desc": "Trek va shahar uchun yaratilgan afsonaviy sport sedan.",
        },
        {
            "name": "BMW iX",
            "year": "2021–2026",
            "type": "Elektromobil (SUV)",
            "hp": "326–619 ot kuchi",
            "engine": "Ikki motorli elektr (76.6–111.5 kVt·soat)",
            "origin": "Germaniya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Zamonaviy texnologiyalarga boy flagman elektromobil.",
        },
        {
            "name": "BMW 7 Series (G70)",
            "year": "2022–2026",
            "type": "Lyuks sedan",
            "hp": "286–544 ot kuchi",
            "engine": "3.0L / 4.4L / Elektr (i7)",
            "origin": "Germaniya",
            "gearbox": "8-pog'onali avtomat",
            "desc": "Yuqori qulaylik va texnologiyaga ega vakillik sedani.",
        },
        {
            "name": "BMW X3 (G45)",
            "year": "2024–2026",
            "type": "Krossover (SUV)",
            "hp": "208–398 ot kuchi",
            "engine": "2.0L / 3.0L Mild-Hybrid",
            "origin": "AQSh / JAR",
            "gearbox": "8-pog'onali avtomat",
            "desc": "Yangi avlod o'rta o'lchamli krossover.",
        },
        {
            "name": "BMW Z4 (G29)",
            "year": "2019–2026",
            "type": "Rodster (Kabriolet)",
            "hp": "197–382 ot kuchi",
            "engine": "2.0L / 3.0L Turbo",
            "origin": "Avstriya",
            "gearbox": "8-pog'onali avtomat / 6-MT",
            "desc": "Yig'iladigan yumshoq tomli ikki o'rindiqli rodster.",
        },
        {
            "name": "BMW M4 CSL",
            "year": "2022–2024",
            "type": "Sport kupe",
            "hp": "550 ot kuchi",
            "engine": "3.0L Twin-Turbo",
            "origin": "Germaniya",
            "gearbox": "8-pog'onali M Steptronic",
            "desc": "Vazni kamaytirilgan maxsus sport kupe.",
        },
    ],
    "Mercedes-Benz": [
        {
            "name": "S-Class (W223)",
            "year": "2020–2026",
            "type": "Lyuks sedan",
            "hp": "367–658 ot kuchi",
            "engine": "3.0L / 4.0L V8 / Plug-in Gibrid",
            "origin": "Germaniya (Sindelfingen)",
            "gearbox": "9G-TRONIC",
            "desc": "Komfort va xavfsizlik bo'yicha etalon lyuks sedan.",
        },
        {
            "name": "G-Class (W465)",
            "year": "2024–2026",
            "type": "Yo'ltanlamas (SUV)",
            "hp": "449–587 ot kuchi",
            "engine": "3.0L / 4.0L V8 / Elektr (G580)",
            "origin": "Avstriya (Grats)",
            "gearbox": "9G-TRONIC",
            "desc": "Afsonaviy kvadrat dizaynli kuchli yo'ltanlamas.",
        },
        {
            "name": "GLC (X254)",
            "year": "2022–2026",
            "type": "Krossover (SUV)",
            "hp": "204–680 ot kuchi",
            "engine": "2.0L Mild-Hybrid / AMG Gibrid",
            "origin": "Germaniya",
            "gearbox": "9G-TRONIC",
            "desc": "Eng ommabop o'rta o'lchamli premium krossover.",
        },
        {
            "name": "E-Class (W214)",
            "year": "2023–2026",
            "type": "Biznes sedan",
            "hp": "204–381 ot kuchi",
            "engine": "2.0L / 3.0L Mild-Hybrid / Gibrid",
            "origin": "Germaniya",
            "gearbox": "9G-TRONIC",
            "desc": "Zamonaviy raqamli salonga ega biznes sedan.",
        },
        {
            "name": "GLE (V167)",
            "year": "2019–2026",
            "type": "Krossover (SUV)",
            "hp": "258–612 ot kuchi",
            "engine": "2.0L–4.0L V8",
            "origin": "AQSh (Alabaster)",
            "gearbox": "9G-TRONIC",
            "desc": "Keng va kuchli oilaviy premium krossover.",
        },
        {
            "name": "C-Class (W206)",
            "year": "2021–2026",
            "type": "Sedan / Universal",
            "hp": "204–680 ot kuchi",
            "engine": "1.5L–2.0L Gibrid",
            "origin": "Germaniya / JAR",
            "gearbox": "9G-TRONIC",
            "desc": "S-Class uslubidagi ixcham biznes avtomobil.",
        },
        {
            "name": "EQS",
            "year": "2021–2026",
            "type": "Elektromobil (Liftbek)",
            "hp": "360–658 ot kuchi",
            "engine": "Elektr motor (108.4 kVt·soat)",
            "origin": "Germaniya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Aerodinamikasi past va uzoq masofaga yuruvchi elektromobil.",
        },
        {
            "name": "AMG GT (C192)",
            "year": "2023–2026",
            "type": "Sport kupe",
            "hp": "476–816 ot kuchi",
            "engine": "4.0L V8 Biturbo / Gibrid",
            "origin": "Germaniya",
            "gearbox": "AMG SPEEDSHIFT MCT 9G",
            "desc": "2+2 o'rindiqli kuchli sport kupe.",
        },
        {
            "name": "GLA (H247)",
            "year": "2020–2026",
            "type": "Ixcham krossover",
            "hp": "163–306 ot kuchi",
            "engine": "1.3L–2.0L Turbo",
            "origin": "Germaniya / Fransiya",
            "gearbox": "7G-DCT / 8G-DCT",
            "desc": "Shahar uchun qulay ixcham Mercedes krossoveri.",
        },
        {
            "name": "V-Class (W447)",
            "year": "2014–2026",
            "type": "Miniven",
            "hp": "163–237 ot kuchi",
            "engine": "2.0L Dizel / Benzin",
            "origin": "Ispaniya (Vitoriya)",
            "gearbox": "9G-TRONIC",
            "desc": "VIP va oilaviy safarlar uchun keng miniven.",
        },
    ],
    "Chevrolet": [
        {
            "name": "Tahoe (GMT1UC)",
            "year": "2021–2026",
            "type": "Katta SUV",
            "hp": "277–420 ot kuchi",
            "engine": "3.0L Dizel / 5.3L / 6.2L V8",
            "origin": "AQSh (Arlington)",
            "gearbox": "10-pog'onali avtomat",
            "desc": "Juda katta va kuchli Amerika yo'ltanlamasi.",
        },
        {
            "name": "Suburban",
            "year": "2021–2026",
            "type": "Katta SUV",
            "hp": "277–420 ot kuchi",
            "engine": "5.3L / 6.2L V8 / 3.0L Dizel",
            "origin": "AQSh",
            "gearbox": "10-pog'onali avtomat",
            "desc": "Eng uzun g'ildirak bazasiga ega oilaviy SUV.",
        },
        {
            "name": "Corvette Stingray (C8)",
            "year": "2020–2026",
            "type": "Superkar / Kupe",
            "hp": "490–1064 ot kuchi",
            "engine": "6.2L V8 (markaziy joylashuv)",
            "origin": "AQSh (Bouling Grin)",
            "gearbox": "8-pog'onali robot (DCT)",
            "desc": "O'rta dvigatelli tezkor sport avtomobil.",
        },
        {
            "name": "Equinox",
            "year": "2024–2026",
            "type": "Krossover (SUV)",
            "hp": "175–288 ot kuchi",
            "engine": "1.5L Turbo / Elektr (Equinox EV)",
            "origin": "Meksika",
            "gearbox": "CVT / 8-pog'onali avtomat",
            "desc": "Zamonaviy kundalik krossover.",
        },
        {
            "name": "Silverado 1500",
            "year": "2019–2026",
            "type": "Pikap",
            "hp": "310–420 ot kuchi",
            "engine": "2.7L Turbo / 5.3L / 6.2L V8",
            "origin": "AQSh / Kanada / Meksika",
            "gearbox": "8/10-pog'onali avtomat",
            "desc": "Mashhur og'ir va universal Amerika pikapi.",
        },
        {
            "name": "Traverse",
            "year": "2024–2026",
            "type": "Katta krossover",
            "hp": "328 ot kuchi",
            "engine": "2.5L Turbo",
            "origin": "AQSh",
            "gearbox": "8-pog'onali avtomat",
            "desc": "Keng salonli zamonaviy krossover.",
        },
        {
            "name": "Malibu",
            "year": "2016–2025",
            "type": "Sedan",
            "hp": "163–250 ot kuchi",
            "engine": "1.5L / 2.0L Turbo",
            "origin": "AQSh / Janubiy Koreya",
            "gearbox": "CVT / 9-pog'onali avtomat",
            "desc": "O'rta o'lchamli qulay sedan.",
        },
        {
            "name": "Onix",
            "year": "2019–2026",
            "type": "Sedan / Xetchbek",
            "hp": "116–132 ot kuchi",
            "engine": "1.0L Turbo / 1.2L",
            "origin": "Xitoy / Braziliya / O'zbekiston",
            "gearbox": "6-pog'onali avtomat/mexanika",
            "desc": "Shahar uchun tejamkor va ixcham sedan.",
        },
        {
            "name": "Tracker",
            "year": "2019–2026",
            "type": "Ixcham krossover",
            "hp": "132 ot kuchi",
            "engine": "1.0L / 1.2L Turbo",
            "origin": "Xitoy / Braziliya / O'zbekiston",
            "gearbox": "6-pog'onali avtomat",
            "desc": "Ixcham va amaliy shahar krossoveri.",
        },
        {
            "name": "Blazer EV",
            "year": "2023–2026",
            "type": "Elektromobil (SUV)",
            "hp": "288–557 ot kuchi",
            "engine": "Elektr motor (Ultium)",
            "origin": "Meksika",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Sportcha uslubdagi elektr krossover.",
        },
    ],
    "Mazda": [
        {
            "name": "CX-90",
            "year": "2023–2026",
            "type": "Katta krossover",
            "hp": "280–340 ot kuchi",
            "engine": "3.3L Turbo 6-silindr / Plug-in Gibrid",
            "origin": "Yaponiya (Hofu)",
            "gearbox": "8-pog'onali avtomat",
            "desc": "Mazda'ning eng katta 3 qatorli flagman krossoveri.",
        },
        {
            "name": "CX-60",
            "year": "2022–2026",
            "type": "Krossover (SUV)",
            "hp": "254–327 ot kuchi",
            "engine": "2.5L Gibrid / 3.3L Turbo",
            "origin": "Yaponiya",
            "gearbox": "8-pog'onali avtomat",
            "desc": "Orqa privodga asoslangan zamonaviy krossover.",
        },
        {
            "name": "CX-5",
            "year": "2017–2026",
            "type": "Krossover (SUV)",
            "hp": "150–256 ot kuchi",
            "engine": "2.0L / 2.5L Skyactiv",
            "origin": "Yaponiya / Xitoy",
            "gearbox": "6-pog'onali avtomat",
            "desc": "Chiroyli dizayn va aniq boshqaruvli krossover.",
        },
        {
            "name": "Mazda3 (BP)",
            "year": "2019–2026",
            "type": "Xetchbek / Sedan",
            "hp": "122–250 ot kuchi",
            "engine": "2.0L / 2.5L Skyactiv",
            "origin": "Yaponiya / Meksika",
            "gearbox": "6-pog'onali avtomat/mexanika",
            "desc": "Premiumga yaqin salonga ega ixcham model.",
        },
        {
            "name": "MX-5 Miata (ND)",
            "year": "2015–2026",
            "type": "Rodster",
            "hp": "132–184 ot kuchi",
            "engine": "1.5L / 2.0L Atmosferik",
            "origin": "Yaponiya (Xirosima)",
            "gearbox": "6-MT / 6-AT",
            "desc": "Dunyodagi eng mashhur yengil rodsterlardan biri.",
        },
        {
            "name": "CX-50",
            "year": "2022–2026",
            "type": "Krossover (SUV)",
            "hp": "187–256 ot kuchi",
            "engine": "2.5L / 2.5L Turbo",
            "origin": "AQSh (Hantsvill)",
            "gearbox": "6-pog'onali avtomat",
            "desc": "Tabiat va faol sayohatlarga moslangan krossover.",
        },
        {
            "name": "CX-30",
            "year": "2019–2026",
            "type": "Ixcham krossover",
            "hp": "122–250 ot kuchi",
            "engine": "2.0L / 2.5L Turbo",
            "origin": "Meksika / Yaponiya",
            "gearbox": "6-pog'onali avtomat",
            "desc": "Mazda3 platformasidagi ixcham krossover.",
        },
        {
            "name": "CX-70",
            "year": "2024–2026",
            "type": "Krossover (SUV)",
            "hp": "280–340 ot kuchi",
            "engine": "3.3L Turbo / Gibrid",
            "origin": "Yaponiya",
            "gearbox": "8-pog'onali avtomat",
            "desc": "Keng 2 qatorli o'rindiqqa ega katta krossover.",
        },
        {
            "name": "Mazda6",
            "year": "2012–2024",
            "type": "Sedan / Universal",
            "hp": "165–250 ot kuchi",
            "engine": "2.0L / 2.5L Turbo",
            "origin": "Yaponiya",
            "gearbox": "6-pog'onali avtomat",
            "desc": "Sportcha ko'rinishli o'rta o'lchamli sedan.",
        },
        {
            "name": "MX-30",
            "year": "2020–2026",
            "type": "Elektromobil / Gibrid",
            "hp": "145–170 ot kuchi",
            "engine": "Elektr / Rotorli gibrid (R-EV)",
            "origin": "Yaponiya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Orqaga ochiluvchi eshiklarga ega noodatiy krossover.",
        },
    ],
    "Subaru": [
        {
            "name": "Outback (BT)",
            "year": "2019–2026",
            "type": "Krossover-universal",
            "hp": "169–260 ot kuchi",
            "engine": "2.5L / 2.4L Turbo Boxer",
            "origin": "Yaponiya / AQSh",
            "gearbox": "Lineartronic CVT",
            "desc": "Doimiy to'liq privod (AWD) va bokser dvigatelli universal.",
        },
        {
            "name": "Forester (SL)",
            "year": "2024–2026",
            "type": "Krossover (SUV)",
            "hp": "180–194 ot kuchi",
            "engine": "2.5L Boxer / Gibrid",
            "origin": "Yaponiya / AQSh",
            "gearbox": "CVT",
            "desc": "Ko'rinishi keng, ishonchli va xavfsiz oilaviy SUV.",
        },
        {
            "name": "WRX (VB)",
            "year": "2022–2026",
            "type": "Sport sedan",
            "hp": "271 ot kuchi",
            "engine": "2.4L Turbo Boxer",
            "origin": "Yaponiya (Gunma)",
            "gearbox": "6-MT / Subaru Performance CVT",
            "desc": "Ralli an'analariga ega to'liq privodli sport sedan.",
        },
        {
            "name": "Crosstrek (GU)",
            "year": "2022–2026",
            "type": "Ixcham krossover",
            "hp": "152–182 ot kuchi",
            "engine": "2.0L / 2.5L Boxer",
            "origin": "Yaponiya / AQSh",
            "gearbox": "Lineartronic CVT",
            "desc": "Yomon yo'llarda ham ishonchli ixcham krossover.",
        },
        {
            "name": "BRZ (ZD8)",
            "year": "2021–2026",
            "type": "Sport kupe",
            "hp": "228 ot kuchi",
            "engine": "2.4L Atmosferik Boxer",
            "origin": "Yaponiya",
            "gearbox": "6-MT / 6-AT",
            "desc": "Yengil va orqa privodli haydovchi uchun kupe.",
        },
        {
            "name": "Ascent",
            "year": "2019–2026",
            "type": "Katta krossover",
            "hp": "260 ot kuchi",
            "engine": "2.4L Turbo Boxer",
            "origin": "AQSh (Indiana)",
            "gearbox": "CVT",
            "desc": "8 o'rindiqqacha bo'lgan eng katta Subaru.",
        },
        {
            "name": "Impreza",
            "year": "2023–2026",
            "type": "Xetchbek",
            "hp": "152 ot kuchi",
            "engine": "2.0L Boxer",
            "origin": "Yaponiya / AQSh",
            "gearbox": "CVT",
            "desc": "To'liq privodli amaliy shahar xetchbeki.",
        },
        {
            "name": "Solterra",
            "year": "2022–2026",
            "type": "Elektromobil (SUV)",
            "hp": "215 ot kuchi",
            "engine": "Ikki motorli elektr (71.4 kVt·soat)",
            "origin": "Yaponiya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Subaru'ning to'liq privodli elektr krossoveri.",
        },
        {
            "name": "Legacy",
            "year": "2020–2025",
            "type": "Sedan",
            "hp": "182–260 ot kuchi",
            "engine": "2.5L / 2.4L Turbo Boxer",
            "origin": "AQSh",
            "gearbox": "CVT",
            "desc": "To'liq privodli qulay o'rta o'lchamli sedan.",
        },
        {
            "name": "Levorg / Layback",
            "year": "2020–2026",
            "type": "Universal / Krossover",
            "hp": "177–275 ot kuchi",
            "engine": "1.8L / 2.4L Turbo Boxer",
            "origin": "Yaponiya",
            "gearbox": "CVT",
            "desc": "Yaponiya bozoriga mo'ljallangan tezkor universal.",
        },
    ],
    "Peugeot": [
        {
            "name": "3008 (P64)",
            "year": "2023–2026",
            "type": "Fastbek-krossover",
            "hp": "136–325 ot kuchi",
            "engine": "1.2L Gibrid / Elektr (e-3008)",
            "origin": "Fransiya (Sosh)",
            "gearbox": "6-pog'onali e-DCT / Elektr",
            "desc": "Zamonaviy i-Cockpit salonli fastbek-krossover.",
        },
        {
            "name": "5008",
            "year": "2024–2026",
            "type": "Katta krossover",
            "hp": "136–325 ot kuchi",
            "engine": "1.2L Gibrid / Elektr (e-5008)",
            "origin": "Fransiya",
            "gearbox": "e-DCT / Elektr",
            "desc": "7 o'rindiqli oilaviy krossover.",
        },
        {
            "name": "208 / e-208",
            "year": "2019–2026",
            "type": "Ixcham xetchbek",
            "hp": "100–156 ot kuchi",
            "engine": "1.2L Benzin/Gibrid / Elektr",
            "origin": "Marokash / Slovakiya / Ispaniya",
            "gearbox": "6-MT / e-DCT / Elektr",
            "desc": "Yorqin dizaynli shahar xetchbeki.",
        },
        {
            "name": "408",
            "year": "2022–2026",
            "type": "Krossover-liftbek",
            "hp": "130–225 ot kuchi",
            "engine": "1.2L / 1.6L Gibrid / Elektr",
            "origin": "Fransiya (Myuluz)",
            "gearbox": "8-pog'onali avtomat / Elektr",
            "desc": "Sedan va krossover xususiyatlarini birlashtirgan model.",
        },
        {
            "name": "508",
            "year": "2018–2026",
            "type": "Liftbek / Universal",
            "hp": "130–360 ot kuchi",
            "engine": "1.5L Dizel / 1.6L Plug-in Gibrid",
            "origin": "Fransiya",
            "gearbox": "8-pog'onali avtomat",
            "desc": "Sportcha siluetli o'rta o'lchamli model.",
        },
        {
            "name": "2008 / e-2008",
            "year": "2019–2026",
            "type": "Ixcham krossover",
            "hp": "100–156 ot kuchi",
            "engine": "1.2L Gibrid / Elektr",
            "origin": "Ispaniya (Vigo)",
            "gearbox": "6-MT / e-DCT / Elektr",
            "desc": "Shahar uchun qulay ixcham krossover.",
        },
        {
            "name": "Rifter / e-Rifter",
            "year": "2018–2026",
            "type": "Miniven",
            "hp": "100–136 ot kuchi",
            "engine": "1.2L / 1.5L Dizel / Elektr",
            "origin": "Ispaniya / Portugaliya",
            "gearbox": "6-MT / 8-AT",
            "desc": "Keng va amaliy oilaviy miniven.",
        },
        {
            "name": "Partner",
            "year": "2018–2026",
            "type": "Furgon / Tijoriy",
            "hp": "100–136 ot kuchi",
            "engine": "1.5L Dizel / Elektr",
            "origin": "Ispaniya / Portugaliya",
            "gearbox": "5/6-MT / 8-AT",
            "desc": "Biznes va yuk tashish uchun ixcham furgon.",
        },
        {
            "name": "Boxer",
            "year": "2006–2026",
            "type": "Katta furgon",
            "hp": "120–180 ot kuchi",
            "engine": "2.2L Dizel",
            "origin": "Italiya (Sevel)",
            "gearbox": "6-pog'onali mexanika",
            "desc": "Katta hajmli tijoriy furgon.",
        },
        {
            "name": "Landtrek",
            "year": "2020–2026",
            "type": "Pikap",
            "hp": "150–210 ot kuchi",
            "engine": "1.9L / 2.2L Dizel / 2.4L Benzin",
            "origin": "Xitoy / Urugvay",
            "gearbox": "6-AT / 6-MT",
            "desc": "Mustahkam o'rta o'lchamli pikap.",
        },
    ],
    "Seat": [
        {
            "name": "Leon (KL)",
            "year": "2020–2026",
            "type": "Xetchbek / Universal",
            "hp": "110–204 ot kuchi",
            "engine": "1.0L–1.5L TSI / eTSI / Plug-in Gibrid",
            "origin": "Ispaniya (Martorel)",
            "gearbox": "6-MT / 7-pog'onali DSG",
            "desc": "Yevropada mashhur sportcha xarakterli xetchbek.",
        },
        {
            "name": "Ateca",
            "year": "2016–2026",
            "type": "Krossover (SUV)",
            "hp": "115–190 ot kuchi",
            "engine": "1.0L–2.0L TSI / TDI",
            "origin": "Chexiya (Kvasini)",
            "gearbox": "6-MT / 7-pog'onali DSG",
            "desc": "Amaliy va ixcham Ispaniya-Chexiya krossoveri.",
        },
        {
            "name": "Arona",
            "year": "2017–2026",
            "type": "Ixcham krossover",
            "hp": "95–150 ot kuchi",
            "engine": "1.0L–1.5L TSI",
            "origin": "Ispaniya (Martorel)",
            "gearbox": "5/6-MT / 7-pog'onali DSG",
            "desc": "Shahar uchun yengil va qulay krossover.",
        },
        {
            "name": "Ibiza (KJ)",
            "year": "2017–2026",
            "type": "Ixcham xetchbek",
            "hp": "80–150 ot kuchi",
            "engine": "1.0L MPI/TSI / 1.5L TSI",
            "origin": "Ispaniya (Martorel)",
            "gearbox": "5/6-MT / 7-pog'onali DSG",
            "desc": "Yoshlarbop ixcham shahar avtomobili.",
        },
        {
            "name": "Tarraco",
            "year": "2018–2024",
            "type": "Katta krossover",
            "hp": "150–245 ot kuchi",
            "engine": "1.5L–2.0L TSI / TDI / Gibrid",
            "origin": "Germaniya (Volfsburg)",
            "gearbox": "6-MT / 7-pog'onali DSG",
            "desc": "7 o'rindiqli oilaviy krossover.",
        },
        {
            "name": "Alhambra",
            "year": "2010–2020",
            "type": "Miniven",
            "hp": "150–220 ot kuchi",
            "engine": "2.0L TDI / TSI",
            "origin": "Portugaliya",
            "gearbox": "6-MT / 6-pog'onali DSG",
            "desc": "Suriluvchi eshikli keng oilaviy miniven.",
        },
        {
            "name": "Mii electric",
            "year": "2019–2021",
            "type": "Elektromobil (Xetchbek)",
            "hp": "83 ot kuchi",
            "engine": "Elektr motor (36.8 kVt·soat)",
            "origin": "Slovakiya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Shahar uchun ixcham elektr xetchbek.",
        },
        {
            "name": "Exeo",
            "year": "2008–2013",
            "type": "Sedan / Universal",
            "hp": "120–211 ot kuchi",
            "engine": "1.6L–2.0L TSI / TDI",
            "origin": "Ispaniya",
            "gearbox": "6-MT / Multitronic / Tiptronic",
            "desc": "Klassik biznes uslubidagi sedan va universal.",
        },
        {
            "name": "Cordoba",
            "year": "1993–2009",
            "type": "Sedan / Kupe",
            "hp": "60–130 ot kuchi",
            "engine": "1.4L–1.9L",
            "origin": "Ispaniya",
            "gearbox": "5-pog'onali mexanika",
            "desc": "Ibiza bazasida yaratilgan ixcham sedan.",
        },
        {
            "name": "Toledo",
            "year": "1991–2019",
            "type": "Liftbek / Sedan",
            "hp": "75–150 ot kuchi",
            "engine": "1.2L–1.8L TSI / TDI",
            "origin": "Ispaniya / Chexiya",
            "gearbox": "5/6-MT / 7-DSG",
            "desc": "Keng yukxonali oilaviy liftbek.",
        },
    ],
    "Rimac": [
        {
            "name": "Nevera",
            "year": "2021–2026",
            "type": "Elektr giperkar",
            "hp": "1914 ot kuchi",
            "engine": "4 ta mustaqil elektr motor (120 kVt·soat)",
            "origin": "Xorvatiya (Zagreb / Sveta Nedelya)",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Tezlanishi nihoyatda yuqori bo'lgan rekordchi elektr giperkar.",
        },
        {
            "name": "Nevera R",
            "year": "2024–2026",
            "type": "Elektr giperkar",
            "hp": "2107 ot kuchi",
            "engine": "4 ta elektr motor (108 kVt·soat)",
            "origin": "Xorvatiya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Nevera'ning trek va burilishlarga moslashtirilgan yanada kuchli versiyasi.",
        },
        {
            "name": "Nevera Time Attack",
            "year": "2023",
            "type": "Elektr giperkar (limitli)",
            "hp": "1914 ot kuchi",
            "engine": "4 ta elektr motor",
            "origin": "Xorvatiya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Rekordlar sharafiga 12 nusxada chiqarilgan maxsus versiya.",
        },
        {
            "name": "C_Two (Prototip)",
            "year": "2018–2020",
            "type": "Elektr giperkar prototipi",
            "hp": "1914 ot kuchi",
            "engine": "4 ta elektr motor",
            "origin": "Xorvatiya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Seriyali Nevera modelining ilk taqdimot prototipi.",
        },
        {
            "name": "Concept_One",
            "year": "2016–2017",
            "type": "Elektr superkar",
            "hp": "1224 ot kuchi",
            "engine": "4 ta elektr motor (82 kVt·soat)",
            "origin": "Xorvatiya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Rimac'ning ilk seriyali elektr superkari (8 dona ishlab chiqarilgan).",
        },
        {
            "name": "Concept_S",
            "year": "2016",
            "type": "Elektr superkar (prototip)",
            "hp": "1384 ot kuchi",
            "engine": "4 ta elektr motor",
            "origin": "Xorvatiya",
            "gearbox": "1-pog'onali reduktor",
            "desc": "Concept_One'ning yengillashtirilgan sport varianti.",
        },
        {
            "name": "e-M3 (BMW E30 konversiya)",
            "year": "2011",
            "type": "Elektr sportkupe",
            "hp": "600 ot kuchi",
            "engine": "Elektr motor",
            "origin": "Xorvatiya",
            "gearbox": "1-pog'onali",
            "desc": "Rimac asoschisi Mate Rimac yasagan ilk elektr loyiha.",
        },
        {
            "name": "Greyp G12 (elektrovelosiped)",
            "year": "2013–2019",
            "type": "Elektr velosiped",
            "hp": "~16 ot kuchi (12 kVt)",
            "engine": "Elektr motor",
            "origin": "Xorvatiya",
            "gearbox": "Ko'p pog'onali transmissiya",
            "desc": "Rimac guruhi tomonidan yaratilgan yuqori quvvatli elektrovelosiped.",
        },
        {
            "name": "Greyp G6",
            "year": "2019–2022",
            "type": "Elektr velosiped",
            "hp": "~1 ot kuchi (750 Vt)",
            "engine": "Elektr motor",
            "origin": "Xorvatiya",
            "gearbox": "11-pog'onali",
            "desc": "Aqlli sensorlarga ega zamonaviy elektrovelosiped.",
        },
        {
            "name": "Bugatti Tourbillon (hamkorlikda)",
            "year": "2024–2026",
            "type": "Gibrid giperkar",
            "hp": "1800 ot kuchi",
            "engine": "8.3L V16 + 3 ta elektr motor",
            "origin": "Fransiya (Molsheim) / Xorvatiya",
            "gearbox": "8-pog'onali robot",
            "desc": "Bugatti Rimac qo'shma korxonasi ishtirokida yaratilgan yangi giperkar.",
        },
    ],
    "Koenigsegg": [
        {
            "name": "Jesko / Jesko Absolut",
            "year": "2024–2026",
            "type": "Megakar / Giperkar",
            "hp": "1280–1600 ot kuchi",
            "engine": "5.0L V8 Twin-Turbo (E85 yoqilg'ida)",
            "origin": "Shvetsiya (Engelholm)",
            "gearbox": "9-pog'onali Light Speed Transmission",
            "desc": "Juda yuqori maksimal tezlikka mo'ljallangan noyob giperkar.",
        },
        {
            "name": "Gemera",
            "year": "2024–2026",
            "type": "4 o'rindiqli megakar",
            "hp": "1400–2300 ot kuchi",
            "engine": "2.0L 3-silindrli Tiny Friendly Giant + Elektr",
            "origin": "Shvetsiya",
            "gearbox": "LST / Direct Drive",
            "desc": "4 kishi sig'adigan noyob megakar.",
        },
        {
            "name": "CC850",
            "year": "2023–2025",
            "type": "Giperkar (limitli)",
            "hp": "1185–1385 ot kuchi",
            "engine": "5.0L V8 Twin-Turbo",
            "origin": "Shvetsiya",
            "gearbox": "6-MT / 9-pog'onali LST",
            "desc": "Kompaniyaning 20 yilligiga bag'ishlangan klassik uslubdagi giperkar.",
        },
        {
            "name": "Regera",
            "year": "2016–2022",
            "type": "Gibrid giperkar",
            "hp": "1500 ot kuchi",
            "engine": "5.0L V8 Twin-Turbo + 3 ta elektr motor",
            "origin": "Shvetsiya",
            "gearbox": "Koenigsegg Direct Drive (uzatmasiz)",
            "desc": "An'anaviy uzatmalar qutisiz gibrid giperkar.",
        },
        {
            "name": "Agera RS",
            "year": "2015–2018",
            "type": "Giperkar",
            "hp": "1160–1360 ot kuchi",
            "engine": "5.0L V8 Twin-Turbo",
            "origin": "Shvetsiya",
            "gearbox": "7-pog'onali robot",
            "desc": "Tezlik rekordlari bilan tanilgan model.",
        },
        {
            "name": "One:1",
            "year": "2014–2015",
            "type": "Megakar (6 nusxa)",
            "hp": "1360 ot kuchi (1 MVt)",
            "engine": "5.0L V8 Twin-Turbo",
            "origin": "Shvetsiya",
            "gearbox": "7-pog'onali robot",
            "desc": "1 kg vaznga 1 ot kuchi nisbati bilan yaratilgan megakar.",
        },
        {
            "name": "Agera R",
            "year": "2011–2014",
            "type": "Giperkar",
            "hp": "940–1140 ot kuchi",
            "engine": "5.0L V8 Twin-Turbo",
            "origin": "Shvetsiya",
            "gearbox": "7-pog'onali robot",
            "desc": "Biomassa/E85 yoqilg'isida quvvati oshuvchi giperkar.",
        },
        {
            "name": "Agera",
            "year": "2010–2011",
            "type": "Giperkar",
            "hp": "940 ot kuchi",
            "engine": "4.7L / 5.0L V8 Twin-Turbo",
            "origin": "Shvetsiya",
            "gearbox": "6-MT / 7-pog'onali robot",
            "desc": "Agera oilasining ilk modeli.",
        },
        {
            "name": "CCXR",
            "year": "2007–2010",
            "type": "Superkar",
            "hp": "1018 ot kuchi",
            "engine": "4.7L V8 Twin-Turbo",
            "origin": "Shvetsiya",
            "gearbox": "6-pog'onali robot",
            "desc": "E85 bioetanol bilan ishlovchi ilk Koenigsegg.",
        },
        {
            "name": "CCX",
            "year": "2006–2010",
            "type": "Superkar",
            "hp": "806–888 ot kuchi",
            "engine": "4.7L V8 Twin-charger",
            "origin": "Shvetsiya",
            "gearbox": "6-MT / 6-pog'onali robot",
            "desc": "Jahon bozorlari uchun sertifikatlangan mashhur superkar.",
        },
    ],
    "Gumpert": [
        {
            "name": "Apollo Sport",
            "year": "2005–2013",
            "type": "Trek superkar",
            "hp": "650 ot kuchi",
            "engine": "4.2L V8 Biturbo (Audi asosida)",
            "origin": "Germaniya (Altenburg)",
            "gearbox": "6-pog'onali yarim avtomat",
            "desc": "Juda katta aerodinamik bosimga ega trek superkari.",
        },
        {
            "name": "Apollo S",
            "year": "2007–2013",
            "type": "Trek superkar",
            "hp": "700 ot kuchi",
            "engine": "4.2L V8 Biturbo",
            "origin": "Germaniya",
            "gearbox": "6-pog'onali yarim avtomat",
            "desc": "Poyga trassalari uchun kuchaytirilgan versiya.",
        },
        {
            "name": "Apollo R",
            "year": "2012",
            "type": "Trek superkar",
            "hp": "860 ot kuchi",
            "engine": "4.2L V8 Biturbo",
            "origin": "Germaniya",
            "gearbox": "6-pog'onali ketma-ket (sequential)",
            "desc": "Eng kuchli seriyali Gumpert Apollo.",
        },
        {
            "name": "Apollo Enraged",
            "year": "2012",
            "type": "Superkar (3 nusxa)",
            "hp": "780 ot kuchi",
            "engine": "4.2L V8 Biturbo",
            "origin": "Germaniya",
            "gearbox": "6-pog'onali yarim avtomat",
            "desc": "Yengillashtirilgan maxsus seriya.",
        },
        {
            "name": "Explosion",
            "year": "2014",
            "type": "Sport kupe",
            "hp": "423 ot kuchi",
            "engine": "2.0L Turbo",
            "origin": "Germaniya",
            "gearbox": "6-pog'onali robot",
            "desc": "Jeneva avtosalonida taqdim etilgan sport kupe.",
        },
        {
            "name": "Nathalie",
            "year": "2019–2021",
            "type": "Elektr/Vodorod sportkupe",
            "hp": "536 ot kuchi",
            "engine": "Elektr + Metanol yonilg'i xujayrasi",
            "origin": "Germaniya",
            "gearbox": "2-pog'onali",
            "desc": "Vodorod/metanol asosidagi noodatiy sportkupe loyihasi.",
        },
        {
            "name": "Apollo Speed",
            "year": "2009",
            "type": "Superkar",
            "hp": "700 ot kuchi",
            "engine": "4.2L V8 Biturbo",
            "origin": "Germaniya",
            "gearbox": "6-pog'onali",
            "desc": "Kamaytirilgan aerodinamik qarshilikka ega versiya.",
        },
        {
            "name": "Apollo Hybrid",
            "year": "2009",
            "type": "Gibrid superkar (konsept)",
            "hp": "850 ot kuchi",
            "engine": "3.3L V8 + Elektr motor",
            "origin": "Germaniya",
            "gearbox": "Avtomat/Robot",
            "desc": "Gibrid texnologiyali tajriba modeli.",
        },
        {
            "name": "Apollo Race Car",
            "year": "2008",
            "type": "Poyga avtomobili",
            "hp": "650–700 ot kuchi",
            "engine": "4.2L V8 Biturbo",
            "origin": "Germaniya",
            "gearbox": "6-pog'onali poyga uzatmasi",
            "desc": "Chidamlilik poygalari uchun tayyorlangan model.",
        },
        {
            "name": "Gumpert Tornante (konsept)",
            "year": "2011",
            "type": "Gran Turismo kupe",
            "hp": "700 ot kuchi",
            "engine": "4.2L V8 Biturbo",
            "origin": "Germaniya / Italiya",
            "gearbox": "6-pog'onali",
            "desc": "Klassik GT uslubidagi konsept avtomobil.",
        },
    ],
    "Spyker": [
        {
            "name": "C8 Preliator",
            "year": "2016–2020",
            "type": "Sport kupe",
            "hp": "525–600 ot kuchi",
            "engine": "4.2L V8 Supercharged",
            "origin": "Niderlandiya / Buyuk Britaniya",
            "gearbox": "6-MT / 6-pog'onali avtomat",
            "desc": "Aviatsiya uslubidagi salonli noyob sport kupe.",
        },
        {
            "name": "C8 Aileron",
            "year": "2009–2017",
            "type": "Sport kupe / Kabriolet",
            "hp": "400 ot kuchi",
            "engine": "4.2L V8 (Audi)",
            "origin": "Niderlandiya (Zeewolde)",
            "gearbox": "6-MT / 6-pog'onali avtomat",
            "desc": "Turbina shaklidagi g'ildirak disklari bilan tanilgan kupe.",
        },
        {
            "name": "C8 Spyder",
            "year": "2002–2009",
            "type": "Rodster",
            "hp": "400–525 ot kuchi",
            "engine": "4.2L V8",
            "origin": "Niderlandiya",
            "gearbox": "6-pog'onali mexanika",
            "desc": "Ochiq tomli alyuminiy kuzovli sport rodster.",
        },
        {
            "name": "C8 Laviolette",
            "year": "2001–2009",
            "type": "Sport kupe",
            "hp": "400–450 ot kuchi",
            "engine": "4.2L V8",
            "origin": "Niderlandiya",
            "gearbox": "6-pog'onali mexanika",
            "desc": "Shisha tomli klassik Spyker kupesi.",
        },
        {
            "name": "C8 Double 12 S",
            "year": "2003–2006",
            "type": "Sport kupe",
            "hp": "420–620 ot kuchi",
            "engine": "4.0L V8",
            "origin": "Niderlandiya",
            "gearbox": "6-pog'onali mexanika",
            "desc": "Uzoq masofali poygalardan ilhomlangan versiya.",
        },
        {
            "name": "D8 Peking-to-Paris (konsept)",
            "year": "2006",
            "type": "Lyuks SUV (konsept)",
            "hp": "500 ot kuchi",
            "engine": "6.0L W12",
            "origin": "Niderlandiya",
            "gearbox": "Avtomat",
            "desc": "Tarixiy avtopoyga sharafiga yaratilgan konsept krossover.",
        },
        {
            "name": "B6 Venator (konsept)",
            "year": "2013",
            "type": "Sport kupe (konsept)",
            "hp": "375 ot kuchi",
            "engine": "V6",
            "origin": "Niderlandiya",
            "gearbox": "6-pog'onali avtomat",
            "desc": "Ixchamroq sport kupe konsepti.",
        },
        {
            "name": "C12 Zagato",
            "year": "2007",
            "type": "Sport kupe (limitli)",
            "hp": "500 ot kuchi",
            "engine": "6.0L W12",
            "origin": "Niderlandiya / Italiya",
            "gearbox": "6-pog'onali avtomat",
            "desc": "Zagato dizayn studiyasi bilan hamkorlikda yaratilgan model.",
        },
        {
            "name": "C8 GT2R",
            "year": "2003–2005",
            "type": "Poyga kupe",
            "hp": "450 ot kuchi",
            "engine": "3.8L V8",
            "origin": "Niderlandiya",
            "gearbox": "6-pog'onali poyga uzatmasi",
            "desc": "GT poygalari uchun tayyorlangan avtomobil.",
        },
        {
            "name": "Spyker 60 HP (tarixiy)",
            "year": "1903–1907",
            "type": "Tarixiy avtomobil",
            "hp": "60 ot kuchi",
            "engine": "8.7L 6-silindrli",
            "origin": "Niderlandiya",
            "gearbox": "Mexanika",
            "desc": "Dunyodagi ilk to'liq privodli (4x4) avtomobillardan biri.",
        },
    ],
}


def groups_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="1️⃣ Eng mashhur markalar", callback_data="grp:g1")],
            [InlineKeyboardButton(text="2️⃣ O'rtacha mashhur markalar", callback_data="grp:g2")],
            [InlineKeyboardButton(text="3️⃣ Deyarli bilishmaydigan markalar", callback_data="grp:g3")],
        ]
    )


def brands_kb(group_key: str) -> InlineKeyboardMarkup:
    brands = BRAND_GROUPS[group_key]["brands"]
    rows = []
    for i in range(0, len(brands), 2):
        row = [
            InlineKeyboardButton(
                text=f"🚗 {brands[i]}", callback_data=f"br:{group_key}:{brands[i]}"
            )
        ]
        if i + 1 < len(brands):
            row.append(
                InlineKeyboardButton(
                    text=f"🚗 {brands[i+1]}",
                    callback_data=f"br:{group_key}:{brands[i+1]}",
                )
            )
        rows.append(row)
    rows.append([InlineKeyboardButton(text="⬅️ Guruhlarga qaytish", callback_data="back_groups")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def models_kb(group_key: str, brand: str) -> InlineKeyboardMarkup:
    models = CAR_MODELS.get(brand, [])[:10]
    rows = []
    for idx, car in enumerate(models):
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{idx + 1}. {car['name']}", callback_data=f"mdl:{brand}:{idx}"
                )
            ]
        )
    rows.append(
        [InlineKeyboardButton(text="⬅️ Markalarga qaytish", callback_data=f"grp:{group_key}")]
    )
    rows.append([InlineKeyboardButton(text="🏠 Asosiy guruhlar", callback_data="back_groups")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def format_car_card(brand: str, car: dict) -> str:
    return (
        f"🚘 <b>{brand} — {car['name']}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📅 <b>Ishlab chiqarilgan yili:</b> {car['year']}\n"
        f"🚙 <b>Turi (kuzov):</b> {car['type']}\n"
        f"🐎 <b>Ot kuchi:</b> {car['hp']}\n"
        f"⚙️ <b>Dvigatel / Quvvat:</b> {car['engine']}\n"
        f"🏭 <b>Ishlab chiqarilgan joyi:</b> {car['origin']}\n"
        f"🕹 <b>Uzatmalar qutisi:</b> {car['gearbox']}\n"
        f"📝 <b>Ma'lumot:</b> {car['desc']}\n\n"
        f"<i>Yoki boshqa model nomini yozib yuboring!</i>"
    )


def find_car_by_query(query: str, preferred_brand: str | None = None) -> tuple[str, dict] | None:
    q = query.strip().lower()
    if not q:
        return None

    if preferred_brand and preferred_brand in CAR_MODELS:
        for car in CAR_MODELS[preferred_brand]:
            if q in car["name"].lower() or car["name"].lower() in q:
                return preferred_brand, car

    for brand, models in CAR_MODELS.items():
        for car in models:
            full_label = f"{brand} {car['name']}".lower()
            if q == car["name"].lower() or q in car["name"].lower() or q in full_label:
                return brand, car

    for brand, models in CAR_MODELS.items():
        if q == brand.lower() and models:
            return brand, models[0]

    return None


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    text = (
        "🚘 <b>Avtomobil Ma'lumotnoma Boti</b>\n\n"
        "Quyidagi <b>3 ta bo'limdan</b> birini tanlang:\n\n"
        "<b>1️⃣ Eng mashhur mashina markalari</b> — deyarli hamma biladigan brendlar.\n"
        "<b>2️⃣ O'rtacha mashhur markalar</b> — ko'p emas, kam ham emas.\n"
        "<b>3️⃣ Deyarli bilishmaydigan markalar</b> — kam uchraydigan / ekzotik brendlar.\n\n"
        "Markani bossangiz <b>oxirgi 10 ta modeli</b> chiqadi yoki o'zingiz xohlagan model nomini yozishingiz mumkin!"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=groups_kb())


@dp.callback_query(F.data == "back_groups")
async def cb_back_groups(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(
        "🏠 <b>3 ta mashina markalari guruhi:</b>\nKerakli bo'limni tanlang:",
        parse_mode="HTML",
        reply_markup=groups_kb(),
    )


@dp.callback_query(F.data.startswith("grp:"))
async def cb_select_group(callback: CallbackQuery) -> None:
    await callback.answer()
    group_key = callback.data.split(":", 1)[1]
    group = BRAND_GROUPS.get(group_key)
    if not group:
        await callback.message.answer("Guruh topilmadi.", reply_markup=groups_kb())
        return

    await callback.message.answer(
        f"<b>{group['title']}</b>\n\nMarkani tanlang (oxirgi 10 ta modeli chiqadi):",
        parse_mode="HTML",
        reply_markup=brands_kb(group_key),
    )


@dp.callback_query(F.data.startswith("br:"))
async def cb_select_brand(callback: CallbackQuery) -> None:
    await callback.answer()
    _, group_key, brand = callback.data.split(":", 2)
    user_selected_brand[callback.from_user.id] = brand

    models = CAR_MODELS.get(brand, [])[:10]
    if not models:
        await callback.message.answer(f"<b>{brand}</b> bo'yicha modellar topilmadi.", parse_mode="HTML")
        return

    await callback.message.answer(
        f"🏷 Marka: <b>{brand}</b>\n"
        f"Oxirgi <b>{len(models)} ta</b> modeldan birini tanlang yoki o'zingiz xohlagan modelni yozing:",
        parse_mode="HTML",
        reply_markup=models_kb(group_key, brand),
    )


@dp.callback_query(F.data.startswith("mdl:"))
async def cb_select_model(callback: CallbackQuery) -> None:
    await callback.answer()
    _, brand, idx_str = callback.data.split(":", 2)
    idx = int(idx_str)
    models = CAR_MODELS.get(brand, [])

    if idx < 0 or idx >= len(models):
        await callback.message.answer("Model topilmadi.")
        return

    car = models[idx]
    card_text = format_car_card(brand, car)
    await callback.message.answer(card_text, parse_mode="HTML", reply_markup=groups_kb())


@dp.message(F.text)
async def handle_custom_model_search(message: Message) -> None:
    query = message.text.strip()
    preferred = user_selected_brand.get(message.from_user.id)
    found = find_car_by_query(query, preferred_brand=preferred)

    if found:
        brand, car = found
        await message.answer(
            format_car_card(brand, car),
            parse_mode="HTML",
            reply_markup=groups_kb(),
        )
    else:
        await message.answer(
            f"❌ <b>«{query}»</b> bo'yicha ma'lumot topilmadi.\n"
            "Iltimos, /start bosing va guruh/marka tanlang yoki model nomini aniqroq yozing (masalan: <i>Camry</i>, <i>M5</i>, <i>Nevera</i>, <i>Jesko</i>).",
            parse_mode="HTML",
            reply_markup=groups_kb(),
        )


async def main() -> None:
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("DIQQAT: BOT_TOKEN o'rniga @BotFather dan olgan tokeningizni kiriting!")
        return
    print("Avtomobil boti ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())