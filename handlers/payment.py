from datetime import datetime, timedelta
import secrets
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram_stars import StarsPayments, MemoryStorage, Checkout, Payment
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import User, Subscription, PaymentRecord
from services import xui

router = Router()

TARIFFS = {
    "comfort":  {"stars": 100, "days": 30,  "devices": 3,  "title": "Комфорт Plus"},
    "business": {"stars": 250, "days": 90,  "devices": 5,  "title": "Бизнес"},
    "premier":  {"stars": 450, "days": 180, "devices": 7,  "title": "Премьер"},
    "daily":    {"stars": 5,   "days": 1,   "devices": 2,  "title": "Посуточно"},
}

# 1. Сначала объявляем функции
async def check(checkout: Checkout) -> None:
    pass

async def on_paid(payment: Payment, message: Message, session: AsyncSession):
    tariff_key = payment.order_id
    t = TARIFFS.get(tariff_key)
    if not t:
        return

    user = await session.scalar(select(User).where(User.telegram_id == payment.user_id))
    if not user:
        return

    # Проверка, чтобы не начислить дважды
    existing = await session.scalar(select(PaymentRecord).where(PaymentRecord.charge_id == payment.charge_id))
    if existing:
        return

    session.add(PaymentRecord(
        telegram_id=user.telegram_id, tariff=tariff_key,
        stars_amount=payment.amount, charge_id=payment.charge_id,
    ))

    sub = await session.scalar(
        select(Subscription).where(Subscription.user_id == user.id, Subscription.is_active == True)
    )
    if sub:
        sub.expires_at = sub.expires_at + timedelta(days=t["days"])
        sub.devices_limit = max(sub.devices_limit, t["devices"])
        if sub.sub_id:
            await xui.extend_subscription(sub.sub_id, t["days"])
    else:
        sub_id, _ = await xui.create_subscription(user.telegram_id, tariff_key, t["devices"], t["days"])
        session.add(Subscription(
            user_id=user.id, tariff=tariff_key, devices_limit=t["devices"],
            expires_at=datetime.utcnow() + timedelta(days=t["days"]), sub_id=sub_id,
        ))

    await session.commit()
    await message.answer(
        f"✅ Оплата получена! Тариф <b>{t['title']}</b> активирован на {t['days']} дн.\n"
        f"Ссылка для подключения — в разделе «🔌 Подключить VPN».", parse_mode="HTML",
    )

# 2. Теперь инициализируем StarsPayments, передавая готовые функции
stars = StarsPayments(
    storage=MemoryStorage(),
    secret=secrets.token_urlsafe(32),
    on_paid=on_paid,
    on_check=check
)

@router.callback_query(F.data.startswith("pay:"))
async def process_payment(callback: CallbackQuery, bot):
    tariff_key = callback.data.split(":")[1]
    t = TARIFFS[tariff_key]
    await stars.send_invoice(
        bot, callback.from_user.id,
        order_id=tariff_key, amount=t["stars"],
        title=t["title"], description=f"Liptan VPN · {t['title']} · {t['days']} дн.",
    )
    await callback.answer()
