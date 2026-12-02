from datetime import datetime, timedelta
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_session
from models import User, Subscription, Device
from keyboards import main_menu_kb, tariffs_kb, devices_kb
from services import xui

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message, session: AsyncSession, is_admin: bool):
    user = await session.scalar(select(User).where(User.telegram_id == message.from_user.id))
    if not user:
        user = User(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            full_name=message.from_user.full_name,
        )
        session.add(user)
        await session.commit()

    if user.is_blocked:
        await message.answer("⛔ Ваш аккаунт заблокирован. Обратитесь в поддержку.")
        return

    await message.answer(
        "☁️ Добро пожаловать в <b>Liptan VPN</b>!\n\n"
        "Здесь ты можешь управлять подпиской, устройствами и обращаться в поддержку.\n\n"
        "Выбери раздел ниже 👇",
        reply_markup=main_menu_kb(),
        parse_mode="HTML",
    )

    # Пробный доступ: 1 день / 1 устройство, один раз
    if not user.trial_used:
        sub_id, url = await xui.create_subscription(user.telegram_id, "trial", 1, 1)
        session.add(Subscription(
            user_id=user.id, tariff="trial", devices_limit=1,
            expires_at=datetime.utcnow() + timedelta(days=1), sub_id=sub_id,
        ))
        session.add(Device(subscription_id=sub_id, name="Trial device"))
        user.trial_used = True
        await session.commit()
        await message.answer(
            f"🎁 Тебе активирован <b>пробный доступ на 1 день</b> (1 устройство).\n\n"
            f"🔗 Ссылка для Happ:\n<code>{url}</code>",
            parse_mode="HTML",
        )

@router.message(F.text == "🔌 Подключить VPN")
async def connect_vpn(message: Message, session: AsyncSession):
    user = await session.scalar(select(User).where(User.telegram_id == message.from_user.id))
    sub = await session.scalar(
        select(Subscription).where(
            Subscription.user_id == user.id,
            Subscription.is_active == True,
            Subscription.expires_at > datetime.utcnow(),
        )
    )
    if not sub:
        await message.answer("❌ У тебя нет активной подписки. Выбери тариф в разделе «💳 Подписка».")
        return

    devices = (await session.scalars(select(Device).where(Device.subscription_id == sub.id))).all()
    if len(devices) >= sub.devices_limit:
        await message.answer(
            f"⚠️ Достигнут лимит устройств ({sub.devices_limit}). "
            "Удали одно из устройств в разделе «📱 Устройства»."
        )
        return

    sub_id, url = await xui.create_subscription(user.telegram_id, sub.tariff, sub.devices_limit, 30)
    session.add(Device(subscription_id=sub.id, name=f"Device {len(devices) + 1}"))
    await session.commit()
    await message.answer(
        f"✅ Устройство добавлено!\n\n🔗 Ссылка для Happ:\n<code>{url}</code>\n\n"
        "Скопируй её и вставь в приложении Happ → «Добавить подписку».",
        parse_mode="HTML",
    )

@router.message(F.text == "👤 Аккаунт")
async def account(message: Message, session: AsyncSession):
    user = await session.scalar(select(User).where(User.telegram_id == message.from_user.id))
    sub = await session.scalar(
        select(Subscription).where(Subscription.user_id == user.id, Subscription.is_active == True)
    )
    traffic = await xui.get_traffic(sub.sub_id) if sub and sub.sub_id else 0
    expires = sub.expires_at.strftime("%d.%m.%Y") if sub else "—"
    await message.answer(
        f"👤 <b>Твой аккаунт</b>\n\n"
        f"Telegram ID: <code>{user.telegram_id}</code>\n"
        f"Регистрация: {user.registered_at.strftime('%d.%m.%Y')}\n"
        f"Подписка до: <b>{expires}</b>\n"
        f"Трафик: {traffic / 1024**2:.1f} МБ",
        parse_mode="HTML",
    )

@router.message(F.text == "📱 Устройства")
async def devices(message: Message, session: AsyncSession):
    user = await session.scalar(select(User).where(User.telegram_id == message.from_user.id))
    sub = await session.scalar(
        select(Subscription).where(Subscription.user_id == user.id, Subscription.is_active == True)
    )
    if not sub:
        await message.answer("Нет активной подписки.")
        return
    devs = (await session.scalars(select(Device).where(Device.subscription_id == sub.id))).all()
    if not devs:
        await message.answer("Устройств пока нет. Нажми «➕ Добавить устройство».", reply_markup=devices_kb(devs))
        return
    text = "\n".join(f"• {d.name} — {d.traffic_used / 1024**2:.1f} МБ" for d in devs)
    await message.answer(f"📱 <b>Устройства</b> ({len(devs)}/{sub.devices_limit})\n\n{text}",
                         reply_markup=devices_kb(devs), parse_mode="HTML")

@router.message(F.text == "💳 Подписка")
async def subscription(message: Message, session: AsyncSession):
    user = await session.scalar(select(User).where(User.telegram_id == message.from_user.id))
    sub = await session.scalar(
        select(Subscription).where(Subscription.user_id == user.id, Subscription.is_active == True)
    )
    if sub:
        await message.answer(
            f"💳 <b>Текущая подписка</b>\n\n"
            f"Тариф: {sub.tariff}\n"
            f"До: {sub.expires_at.strftime('%d.%m.%Y')}\n"
            f"Устройств: {sub.devices_limit}\n\n"
            "Выбери тариф для продления или покупки:",
            reply_markup=tariffs_kb(), parse_mode="HTML",
        )
    else:
        await message.answer("💳 <b>Выбери тариф:</b>", reply_markup=tariffs_kb(), parse_mode="HTML")

@router.message(F.text == "📖 Инструкция")
async def instructions(message: Message):
    await message.answer(
        "📖 <b>Инструкция</b>\n\n"
        "1. Скачай <b>Happ</b> (iOS / Android / Windows / macOS).\n"
        "2. Нажми «Добавить подписку».\n"
        "3. Вставь ссылку, которую выдал бот.\n"
        "4. Нажми «Подключиться».\n\n"
        "Если не работает — напиши в 🆘 Поддержку.",
        parse_mode="HTML",
    )

@router.callback_query(F.data.startswith("dev_del:"))
async def delete_device(callback, session: AsyncSession):
    dev_id = int(callback.data.split(":")[1])
    dev = await session.get(Device, dev_id)
    if dev:
        await session.delete(dev)
        await session.commit()
    await callback.answer("Устройство удалено")
    await callback.message.edit_text("✅ Устройство удалено.")
