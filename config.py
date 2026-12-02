import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Config:
    bot_token: str
    database_url: str
    owner_id: int
    co_admin_id: int
    support_chat_id: int
    xui_base_url: str
    xui_token: str
    xui_sub_domain: str

def load_config() -> Config:
    return Config(
        bot_token=os.environ["BOT_TOKEN"],
        database_url=os.environ["DATABASE_URL"],
        owner_id=int(os.environ["OWNER_ID"]),
        co_admin_id=int(os.environ["CO_ADMIN_ID"]),
        support_chat_id=int(os.environ["SUPPORT_CHAT_ID"]),
        xui_base_url=os.getenv("XUI_BASE_URL", ""),
        xui_token=os.getenv("XUI_TOKEN", ""),
        xui_sub_domain=os.getenv("XUI_SUB_DOMAIN", ""),
    )
