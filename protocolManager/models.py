"""protocolManager 的数据模型定义。

等你提供最终表结构后，在这里补充具体模型。
"""

from sqlmodel import SQLModel


class BaseModel(SQLModel):
    """通用基础模型，后续可放共享字段或公共行为。"""
