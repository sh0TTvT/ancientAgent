"""
基于大模型的历史遗迹信息交互平台 - 数据库连接配置
使用SQLAlchemy管理MySQL数据库连接
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# 创建数据库引擎
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
    echo=settings.DEBUG
)

# 创建会话类
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基础模型类
Base = declarative_base()


def get_db():
    """
    获取数据库会话依赖项
    用于FastAPI的依赖注入
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    初始化数据库表
    在应用启动时调用
    """
    # 导入所有模型以确保它们被注册到Base.metadata
    from app.models import user, heritage_site, chat_session, chat_message
    
    # 创建所有表
    Base.metadata.create_all(bind=engine) 