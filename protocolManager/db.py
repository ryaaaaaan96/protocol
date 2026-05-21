"""protocolManager 项目的数据库基础配置。

本模块只负责数据库连接、引擎和会话等公共能力。
具体业务表模型请放在 `protocolManager/models.py`。
"""

from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "app.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

# SQLite 在多上下文访问时需要关闭同线程检查。
ENGINE = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})


def init_db() -> None:
    """创建 SQLModel 元数据中已注册的全部表。"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SQLModel.metadata.create_all(ENGINE)


def get_session() -> Session:
    """创建并返回一个新的数据库会话。"""
    return Session(ENGINE)
