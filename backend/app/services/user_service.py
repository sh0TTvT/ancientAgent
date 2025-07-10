"""
基于大模型的历史遗迹信息交互平台 - 用户服务
提供用户相关的业务逻辑功能
"""

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate, UserResetPassword
from app.utils.security import get_password_hash, verify_password
from loguru import logger


class UserService:
    """用户服务类"""
    
    def create_user(self, db: Session, user_create: UserCreate) -> Optional[User]:
        """
        创建新用户
        
        Args:
            db: 数据库会话
            user_create: 用户创建数据
            
        Returns:
            User: 创建的用户对象，失败返回None
        """
        try:
            # 检查用户名是否已存在
            existing_user = db.query(User).filter(User.username == user_create.username).first()
            if existing_user:
                logger.warning(f"用户名已存在: {user_create.username}")
                return None
            
            # 创建新用户
            hashed_password = get_password_hash(user_create.password)
            db_user = User(
                username=user_create.username,
                password_hash=hashed_password,
                email=user_create.email,
                role=user_create.role
            )
            
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            
            logger.info(f"创建用户成功: {user_create.username}")
            return db_user
            
        except IntegrityError as e:
            db.rollback()
            logger.error(f"创建用户失败（数据库约束错误）: {str(e)}")
            return None
        except Exception as e:
            db.rollback()
            logger.error(f"创建用户失败: {str(e)}")
            return None
    
    def get_user_by_username(self, db: Session, username: str) -> Optional[User]:
        """
        根据用户名获取用户
        
        Args:
            db: 数据库会话
            username: 用户名
            
        Returns:
            User: 用户对象，不存在返回None
        """
        return db.query(User).filter(User.username == username).first()
    
    def get_user_by_id(self, db: Session, user_id: int) -> Optional[User]:
        """
        根据用户ID获取用户
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            
        Returns:
            User: 用户对象，不存在返回None
        """
        return db.query(User).filter(User.id == user_id).first()
    
    def update_user(self, db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """
        更新用户信息
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            user_update: 更新数据
            
        Returns:
            User: 更新后的用户对象，失败返回None
        """
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                return None
            
            # 更新字段
            if user_update.email is not None:
                user.email = user_update.email
            if user_update.role is not None:
                user.role = user_update.role
            
            db.commit()
            db.refresh(user)
            
            logger.info(f"更新用户信息成功: {user.username}")
            return user
            
        except Exception as e:
            db.rollback()
            logger.error(f"更新用户信息失败: {str(e)}")
            return None
    
    def reset_password(
        self, 
        db: Session, 
        user_id: int, 
        reset_data: UserResetPassword
    ) -> bool:
        """
        重置用户密码
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            reset_data: 重置密码数据
            
        Returns:
            bool: 重置是否成功
        """
        try:
            user = self.get_user_by_id(db, user_id)
            if not user:
                logger.warning(f"用户不存在: {user_id}")
                return False
            
            # 验证旧密码
            if not verify_password(reset_data.old_password, user.password_hash):
                logger.warning(f"旧密码验证失败: {user.username}")
                return False
            
            # 更新密码
            user.password_hash = get_password_hash(reset_data.new_password)
            db.commit()
            
            logger.info(f"密码重置成功: {user.username}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"密码重置失败: {str(e)}")
            return False
    
    def authenticate_user(self, db: Session, username: str, password: str) -> Optional[User]:
        """
        验证用户身份
        
        Args:
            db: 数据库会话
            username: 用户名
            password: 密码
            
        Returns:
            User: 验证成功返回用户对象，失败返回None
        """
        user = self.get_user_by_username(db, username)
        if not user:
            return None
            
        if not verify_password(password, user.password_hash):
            return None
            
        return user
    
    def is_admin(self, user: User) -> bool:
        """
        检查用户是否为管理员
        
        Args:
            user: 用户对象
            
        Returns:
            bool: 是否为管理员
        """
        return user.role == UserRole.admin


# 全局用户服务实例
user_service = UserService() 