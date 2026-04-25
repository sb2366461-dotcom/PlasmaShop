import asyncio
import logging
import os
import json
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile

# ======================== НАСТРОЙКИ ========================
BOT_TOKEN = "8108734209:AAGCr-T-Yr49NfN4CN-JGrghGk7iVFk7TLA"  # ЗАМЕНИТЕ
SUPPORT_BOT_USERNAME = "@plazma_support_bot"  # Бот-поддержка
SUPPORT_PERSONAL_USERNAME = "@plazma_support"  # Личная поддержка

# Курсы криптовалют (1 единица = X рублей)
CRYPTO_RATES = {
    "BTC": 5904451,
    "ETH": 175758,
    "USDT_TRC20": 75.51,
    "USDT_ERC20": 75.51,
    "DOGE": 7.42,
    "LTC": 4262.58,
    "TRX": 24.76
}

# Отображаемые названия для криптовалют
CRYPTO_NAMES = {
    "BTC": "Bitcoin (BTC)",
    "ETH": "Ethereum (ETH)",
    "USDT_TRC20": "Tether (USDT TRC20)",
    "USDT_ERC20": "Tether (USDT ERC20)",
    "DOGE": "Dogecoin (DOGE)",
    "LTC": "Litecoin (LTC)",
    "TRX": "TRON (TRX)"
}

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# ======================== КОНФИГ ========================
CONFIG_FILE = "config.txt"

default_config = {
    "welcome_text": (
        "🔥 ДОБРО ПОЖАЛОВАТЬ В «ПЛАЗМА ШОП» 🔥\n\n"
        "Лучший выбор в твоём городе.\n"
        "Работаем быстро, чисто, безопасно.\n\n"
        "🟢 ТОЛЬКО ПРОВЕРЕННЫЙ ТОВАР\n"
        "🟢 АВТОМАТИЧНАЯ ВЫДАЧА ЗАКЛАДКИ\n"
        "🟢 КРУГЛОСУТОЧНАЯ ПОДДЕРЖКА\n\n"
        "❗ Перед использованием выбери свой город и регион.\n"
        "⬇️ Нажми на кнопку ниже, чтобы выбрать город."
    ),
    "welcome_photo": "welcome_photo.jpg",
    "about_shop": (
        "🏆 О МАГАЗИНЕ «ПЛАЗМА ШОП» 🏆\n\n"
        "📅 Работаем с 2016 года.\n"
        "👥 Более 87 000 счастливых исследователей выбрали нас.\n"
        "⭐ Средний рейтинг 4.9/5 на независимых площадках (данные за 2025 год).\n\n"
        "Мы — команда энтузиастов, которая предоставляет информационные навигационные услуги в формате геоквеста.\n\n"
        "Почему выбирают нас:\n"
        "✅ Стабильность — 9 лет на рынке\n"
        "✅ Автоматическая выдача метки сразу после подтверждения\n"
        "✅ Поддержка 24/7"
    ),
    "about_photo": "about_photo.jpg",
    "privacy": (
        "🔒 ПОЛИТИКА КОНФИДЕНЦИАЛЬНОСТИ\n\n"
        "Вы не покупаете физический товар. Вы приобретаете информационную услугу — "
        "координаты для участия в геолокационном квесте.\n\n"
        "Все данные о заказах хранятся в зашифрованном виде. "
        "Логи не передаются третьим лицам."
    ),
    "how_to_order": (
        "❓ КАК СДЕЛАТЬ ЗАКАЗ\n\n"
        "1. Выбери товар в разделе «Ассортимент».\n"
        "2. Укажи количество.\n"
        "3. Выбери способ оплаты.\n"
        "4. После оплаты перейди в поддержку и пришли скриншот чека.\n"
        "5. Координаты закладки придут после проверки оплаты."
    ),
    "common_description": "📦 В наличии. Отличное качество.",
    "no_payment_method_text": "❌ Нет нужного метода оплаты? Напиши в поддержку, мы подберём удобный вариант.",
    "products": {
        "Alpha-PVP": {
            "price": {"1": 1800, "2": 3600, "4": 5000},
            "type": "кристаллы",
            "photo": "alpha_pvp.jpg"
        },
        "M-метаморфоза": {
            "price": {"1": 1600, "2": 2700, "5": 5000},
            "type": "кристаллы",
            "photo": "meth.jpg"
        },
        "C-Natrium": {
            "price": {"1": 4000, "2": 7000, "5": 10000},
            "type": "порошок",
            "photo": "cocaine.jpg"
        },
        "Herb Green": {"price": {"1": 700, "3": 1900, "5": 3000}, "type": "шишки",
                       "photo": "weed.jpg"},
        "X-Tune": {"price": {"2": 1000, "5": 2300, "10": 4000}, "type": "таблетки",
                   "photo": "ecstasy.jpg"},
        "L-конструктор": {"price": {"1": 1100, "5": 5000, "10": 9000}, "type": "марки",
                          "photo": "lsd.jpg"},
        "Псилоцибин": {"price": {"1": 1500, "3": 4000, "5": 6000}, "type": "грибы",
                       "photo": "psilocybin.jpg"}
    },
    "cities": {
        "msk": "Москва",
        "spb": "Санкт-Петербург",
        "sochi": "Сочи (Краснодарский край)",
        "kazan": "Казань (Татарстан)",
        "kld": "Калининград",
        "nnov": "Нижний Новгород",
        "ekb": "Екатеринбург",
        "krasnodar": "Краснодар",
        "rostov": "Ростов-на-Дону",
        "vladivostok": "Владивосток",
        "nsk": "Новосибирск",
        "anapa": "Анапа",
        "irkutsk": "Иркутск",
        "samara": "Самара",
        "ufa": "Уфа",
        "volgograd": "Волгоград",
        "voronezh": "Воронеж",
        "perm": "Пермь",
        "chel": "Челябинск",
        "krsk": "Красноярск",
        "tyumen": "Тюмень",
        "murmansk": "Мурманск",
        "khabarovsk": "Хабаровск",
        "yaroslavl": "Ярославль",
        "tula": "Тула"
    },
    "crypto_wallets": {
        "BTC": "bc1q5wh8l6fkrrypejstpypp4g0t3ek574thv6mqd2",
        "ETH": "0xDbbDBc2A3c1eeaeb2Db60Ead86566a9b1678B927",
        "USDT_TRC20": "TX16rAMJzFeVZ1AEY64Rq4nL2joSEgpFqM",
        "USDT_ERC20": "0xDbbDBc2A3c1eeaeb2Db60Ead86566a9b1678B927",
        "DOGE": "D7WKbTFbCGUKhakHtHEJ9Xpd3GGnKqwTES",
        "LTC": "ltc1qfnmf9eh4xkl98zhamd9387r040dgqyf5mlnw2q",
        "TRX": "TX16rAMJzFeVZ1AEY64Rq4nL2joSEgpFqM"
    }
}


def load_config():
    if not os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(default_config, f, ensure_ascii=False, indent=4)
        return default_config
    else:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)


config = load_config()


# ======================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ========================

def convert_rub_to_crypto(rub_amount, crypto_currency):
    """Конвертирует рубли в криптовалюту"""
    rate = CRYPTO_RATES.get(crypto_currency, 1)
    if rate == 0:
        return 0
    result = rub_amount / rate
    return round(result, 8)


def get_crypto_display_name(crypto_key):
    """Возвращает отображаемое название криптовалюты"""
    return CRYPTO_NAMES.get(crypto_key, crypto_key)


# ======================== FSM СОСТОЯНИЯ ========================
class RegState(StatesGroup):
    waiting_city = State()


class OrderState(StatesGroup):
    choosing_product = State()
    choosing_weight = State()
    choosing_payment = State()
    waiting_confirm = State()


# ======================== КЛАВИАТУРЫ ========================

def get_cities_kb():
    buttons = [[InlineKeyboardButton(text=name, callback_data=f"city_{key}")] for key, name in config["cities"].items()]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_main_menu_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 О магазине", callback_data="menu_about")],
        [InlineKeyboardButton(text="📦 Ассортимент", callback_data="menu_products")],
        [InlineKeyboardButton(text="❓ Как сделать заказ", callback_data="menu_howto")],
        [InlineKeyboardButton(text="🔒 Политика", callback_data="menu_privacy")],
        [InlineKeyboardButton(text="📞 Поддержка", callback_data="menu_support")]
    ])


def get_products_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=name, callback_data=f"product_{name}")] for name in
                         config["products"].keys()])


def get_weights_kb(product_name):
    weights = config["products"][product_name]["price"].keys()
    buttons = []
    for w in weights:
        price = config["products"][product_name]["price"][w]
        buttons.append([InlineKeyboardButton(text=f"{w} г — {price}₽", callback_data=f"weight_{w}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_payment_kb():
    """Клавиатура выбора криптовалюты с отображением курса"""
    buttons = []
    for crypto in config["crypto_wallets"].keys():
        rate = CRYPTO_RATES.get(crypto, 0)
        display_name = get_crypto_display_name(crypto)
        buttons.append([InlineKeyboardButton(
            text=f"{display_name} (1 = {rate:,.2f}₽)",
            callback_data=f"pay_{crypto}"
        )])
    buttons.append([InlineKeyboardButton(text="❌ Нет нужного метода оплаты", callback_data="no_payment_method")])
    buttons.append([InlineKeyboardButton(text="📞 Написать в поддержку", callback_data="support_request")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_support_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🤖 Бот поддержки", url=f"https://t.me/{SUPPORT_BOT_USERNAME.replace('@', '')}")],
        [InlineKeyboardButton(text="👤 Личная поддержка",
                              url=f"https://t.me/{SUPPORT_PERSONAL_USERNAME.replace('@', '')}")],
        [InlineKeyboardButton(text="◀️ Назад в меню", callback_data="menu_main")]
    ])


# ======================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ДЛЯ ОТПРАВКИ ========================

async def send_main_message(chat_id, text: str, photo_url: str, reply_markup):
    try:
        if os.path.exists(photo_url):
            photo = FSInputFile(photo_url)
            await bot.send_photo(chat_id=chat_id, photo=photo, caption=text, reply_markup=reply_markup)
        else:
            await bot.send_photo(chat_id=chat_id, photo=photo_url, caption=text, reply_markup=reply_markup)
    except Exception:
        await bot.send_message(chat_id=chat_id, text=text, reply_markup=reply_markup)


# ======================== ОБРАБОТЧИКИ ========================

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await send_main_message(message.chat.id, config["welcome_text"], config["welcome_photo"], get_cities_kb())
    await state.set_state(RegState.waiting_city)


@dp.callback_query(RegState.waiting_city, F.data.startswith("city_"))
async def city_chosen(callback: types.CallbackQuery, state: FSMContext):
    city_key = callback.data.split("_", 1)[1]
    full_city_name = config["cities"].get(city_key, city_key)
    await state.update_data(city=full_city_name)
    await callback.message.delete()
    await send_main_message(
        callback.message.chat.id,
        f"✅ Город установлен: {full_city_name}\n\nДобро пожаловать в «ПЛАЗМА ШОП»!",
        config["welcome_photo"],
        get_main_menu_kb()
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("menu_"))
async def handle_menu(callback: types.CallbackQuery, state: FSMContext):
    action = callback.data.split("_", 1)[1]
    user_data = await state.get_data()

    if "city" not in user_data and action not in ["about", "support", "main"]:
        await callback.answer("Сначала выбери город через /start", show_alert=True)
        return

    await callback.message.delete()

    if action == "about":
        await send_main_message(callback.message.chat.id, config["about_shop"], config["about_photo"],
                                get_main_menu_kb())
    elif action == "products":
        await send_main_message(callback.message.chat.id, "📦 Выбери товар:", config["welcome_photo"], get_products_kb())
        await state.set_state(OrderState.choosing_product)
    elif action == "howto":
        await send_main_message(callback.message.chat.id, config["how_to_order"], config["welcome_photo"],
                                get_main_menu_kb())
    elif action == "privacy":
        await send_main_message(callback.message.chat.id, config["privacy"], config["welcome_photo"],
                                get_main_menu_kb())
    elif action == "support":
        await send_main_message(callback.message.chat.id, "📞 Выберите способ связи с поддержкой:",
                                config["welcome_photo"], get_support_kb())
    elif action == "main":
        await send_main_message(callback.message.chat.id, "🏠 Главное меню:", config["welcome_photo"],
                                get_main_menu_kb())

    await callback.answer()


@dp.callback_query(OrderState.choosing_product, F.data.startswith("product_"))
async def select_product(callback: types.CallbackQuery, state: FSMContext):
    product_name = callback.data.split("_", 1)[1]
    await state.update_data(product=product_name)
    product_info = config["products"][product_name]
    await callback.message.delete()
    await send_main_message(
        callback.message.chat.id,
        f"🔹 ТОВАР: {product_name}\n🔹 ВИД: {product_info['type']}\n\n{config['common_description']}\n\nВыбери вес:",
        product_info["photo"],
        get_weights_kb(product_name)
    )
    await state.set_state(OrderState.choosing_weight)
    await callback.answer()


@dp.callback_query(OrderState.choosing_weight, F.data.startswith("weight_"))
async def select_weight(callback: types.CallbackQuery, state: FSMContext):
    weight = callback.data.split("_", 1)[1]
    data = await state.get_data()
    product = data["product"]
    price = config["products"][product]["price"][weight]
    await state.update_data(weight=weight, price_rub=price)
    await callback.message.delete()
    await send_main_message(
        callback.message.chat.id,
        f"✅ Вес: {weight} г\n💰 Цена: {price}₽\n\nВыбери способ оплаты:",
        config["welcome_photo"],
        get_payment_kb()
    )
    await state.set_state(OrderState.choosing_payment)
    await callback.answer()


@dp.callback_query(OrderState.choosing_payment, F.data == "no_payment_method")
async def no_payment_method(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.delete()
    await send_main_message(
        callback.message.chat.id,
        config["no_payment_method_text"],
        config["welcome_photo"],
        get_support_kb()
    )
    await state.clear()
    await callback.answer()


@dp.callback_query(OrderState.choosing_payment, F.data.startswith("pay_"))
async def select_payment(callback: types.CallbackQuery, state: FSMContext):
    crypto_key = callback.data.split("_", 1)[1]
    wallet = config["crypto_wallets"].get(crypto_key)
    data = await state.get_data()
    product = data["product"]
    weight = data["weight"]
    rub_price = data["price_rub"]
    city = data.get("city", "Не выбран")

    # Конвертируем рубли в выбранную криптовалюту
    crypto_amount = convert_rub_to_crypto(rub_price, crypto_key)
    crypto_display = get_crypto_display_name(crypto_key)

    await state.update_data(crypto=crypto_display, wallet=wallet, crypto_amount=crypto_amount)

    await callback.message.delete()

    payment_support_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🤖 Бот поддержки", url=f"https://t.me/{SUPPORT_BOT_USERNAME.replace('@', '')}")],
        [InlineKeyboardButton(text="👤 Личная поддержка",
                              url=f"https://t.me/{SUPPORT_PERSONAL_USERNAME.replace('@', '')}")],
        [InlineKeyboardButton(text="◀️ В главное меню", callback_data="menu_main")]
    ])

    await send_main_message(
        callback.message.chat.id,
        f"💳 ОПЛАТА\n\n"
        f"Товар: {product}\n"
        f"Вес: {weight} г\n"
        f"Сумма: {rub_price}₽\n\n"
        f"Криптовалюта: {crypto_display}\n"
        f"К оплате: {crypto_amount:.8f}\n"
        f"Кошелёк:\n`{wallet}`\n\n"
        f"❗ ПОСЛЕ ОПЛАТЫ:\n"
        f"1. Напиши /confirm\n"
        f"2. Свяжись с поддержкой (кнопки ниже)\n"
        f"3. Пришли скриншот чека\n\n"
        f"Координаты закладки придут после проверки.",
        config["welcome_photo"],
        payment_support_kb
    )
    await state.set_state(OrderState.waiting_confirm)
    await callback.answer()


@dp.callback_query(F.data == "support_request")
async def support_request(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.delete()
    await send_main_message(
        callback.message.chat.id,
        "📞 Свяжитесь с поддержкой:",
        config["welcome_photo"],
        get_support_kb()
    )
    await state.clear()
    await callback.answer()


@dp.message(Command("confirm"))
async def confirm_order(message: types.Message):
    with open("orders.txt", "a", encoding="utf-8") as f:
        f.write(f"{message.from_user.id} | @{message.from_user.username} | /confirm вызван\n")

    confirm_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🤖 Бот поддержки", url=f"https://t.me/{SUPPORT_BOT_USERNAME.replace('@', '')}")],
        [InlineKeyboardButton(text="👤 Личная поддержка",
                              url=f"https://t.me/{SUPPORT_PERSONAL_USERNAME.replace('@', '')}")]
    ])

    await message.answer(
        "📝 Ваш заказ принят.\n\n"
        "Для получения координат закладки свяжитесь с поддержкой:\n"
        "Пришлите скриншот чека об оплате.",
        reply_markup=confirm_kb
    )


# ======================== ЗАПУСК ========================
async def main():
    print("Бот «ПЛАЗМА X» запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
