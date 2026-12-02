"""
ЗАГЛУШКА для 3x-ui.
Когда появится VPS: раскомментируй блок с threexui внизу
и заполни XUI_BASE_URL / XUI_TOKEN в .env.
"""

import uuid
from datetime import datetime, timedelta

async def create_subscription(
    telegram_id: int,
    tariff: str,
    devices_limit: int,
    days: int,
) -> tuple[str, str]:
    """
    Возвращает (sub_id, subscription_url).
    Сейчас — фейковая ссылка. Позже — реальный вызов 3x-ui API.
    """
    fake_sub_id = f"liptan_{telegram_id}_{uuid.uuid4().hex[:12]}"
    fake_url = f"https://demo.liptan-vpn.example/sub/{fake_sub_id}"
    return fake_sub_id, fake_url

async def get_traffic(sub_id: str) -> int:
    """Заглушка: 0 байт потрачено."""
    return 0

async def delete_client(sub_id: str) -> bool:
    """Заглушка: всегда успех."""
    return True

async def extend_subscription(sub_id: str, extra_days: int) -> bool:
    """Заглушка: всегда успех."""
    return True

# ─────────────────────────────────────────────────────────────
# РЕАЛЬНАЯ РЕАЛИЗАЦИЯ (раскомментировать после покупки VPS)
# ─────────────────────────────────────────────────────────────
#
# from threexui import Panel
# from config import load_config
#
# cfg = load_config()
# panel = Panel(base_url=cfg.xui_base_url, token=cfg.xui_token)
#
# async def create_subscription(telegram_id, tariff, devices_limit, days):
#     client = await panel.clients.create(
#         email=f"tg_{telegram_id}_{uuid.uuid4().hex[:8]}",
#         limit_ip=devices_limit,
#         expires_at=datetime.utcnow() + timedelta(days=days),
#     )
#     sub_id = client.sub_id
#     url = f"{cfg.xui_sub_domain}/sub/{sub_id}"
#     return sub_id, url
