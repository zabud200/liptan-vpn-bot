from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def main_menu_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔌 Подключить VPN")],
            [KeyboardButton(text="👤 Аккаунт"), KeyboardButton(text="📱 Устройства")],
            [KeyboardButton(text="💳 Подписка"), KeyboardButton(text="🆘 Поддержка")],
            [KeyboardButton(text="📖 Инструкция")],
        ],
        resize_keyboard=True,
    )

def tariffs_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Комфорт Plus — 100 ⭐ / 1 мес / 3 устр.", callback_data="pay:comfort")],
        [InlineKeyboardButton(text="Бизнес — 250 ⭐ / 3 мес / 5 устр.", callback_data="pay:business")],
        [InlineKeyboardButton(text="Премьер — 450 ⭐ / 6 мес / 7 устр.", callback_data="pay:premier")],
        [InlineKeyboardButton(text="Посуточно — 5 ⭐ / 1 день / 2 устр.", callback_data="pay:daily")],
    ])

def devices_kb(devices: list) -> InlineKeyboardMarkup:
    kb = [[InlineKeyboardButton(text=f"🗑 {d.name}", callback_data=f"dev_del:{d.id}")] for d in devices]
    kb.append([InlineKeyboardButton(text="➕ Добавить устройство", callback_data="dev_add")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def admin_menu_kb(is_owner: bool) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="👥 Пользователи", callback_data="adm:users")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="adm:stats")],
        [InlineKeyboardButton(text="📨 Тикеты", callback_data="adm:tickets")],
        [InlineKeyboardButton(text="📢 Рассылка", callback_data="adm:broadcast")],
    ]
    if is_owner:
        rows.insert(2, [InlineKeyboardButton(text="🎟 Выдать доступ", callback_data="adm:grant")])
        rows.append([InlineKeyboardButton(text="⚙️ Настройки", callback_data="adm:settings")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def support_categories_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❓ Задать вопрос", callback_data="ticket:question")],
        [InlineKeyboardButton(text="🔌 Проблемы с подключением", callback_data="ticket:connection")],
        [InlineKeyboardButton(text="👤 Проблемы с аккаунтом", callback_data="ticket:account")],
        [InlineKeyboardButton(text="💬 Другой вопрос", callback_data="ticket:other")],
    ])
