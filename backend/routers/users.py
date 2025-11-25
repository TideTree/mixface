"""
用户相关 API 路由
注册、登录、个人信息管理
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import re

from database import get_db
from models import User
from auth import (
    get_password_hash, 
    verify_password, 
    create_access_token,
    get_current_user,
    get_required_user
)
from schemas import (
    UserCreate, 
    UserLogin, 
    UserResponse, 
    TokenResponse,
    UserUpdate,
    MessageResponse
)

router = APIRouter(prefix="/api/user", tags=["用户"])


@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """用户注册"""
    # 验证用户名
    if not re.match(r'^[\w\u4e00-\u9fa5]{2,20}$', user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名只能包含字母、数字、下划线和中文，长度2-20"
        )
    
    # 验证密码
    if len(user_data.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="密码长度至少6位"
        )
    
    # 检查用户名是否已存在
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已被使用"
        )
    
    # 检查邮箱是否已存在
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )
    
    # 创建用户
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        points=50,  # 注册奖励
        total_points=50,
        created_at=datetime.utcnow(),
        last_login=datetime.utcnow()
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # 生成 token
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user)
    )


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """用户登录"""
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误"
        )
    
    # 更新登录时间
    user.last_login = datetime.utcnow()
    db.commit()
    db.refresh(user)
    
    # 生成 token
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user)
    )


@router.get("/profile", response_model=UserResponse)
async def get_profile(user: User = Depends(get_required_user)):
    """获取当前用户信息"""
    return UserResponse.model_validate(user)


@router.put("/profile", response_model=UserResponse)
async def update_profile(
    updates: UserUpdate, 
    user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """更新用户信息"""
    if updates.username:
        if not re.match(r'^[\w\u4e00-\u9fa5]{2,20}$', updates.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名格式不正确"
            )
        # 检查用户名是否被占用
        existing = db.query(User).filter(
            User.username == updates.username,
            User.id != user.id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已被使用"
            )
        user.username = updates.username
    
    if updates.avatar:
        user.avatar = updates.avatar
    
    user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user)
    
    return UserResponse.model_validate(user)


@router.get("/stats")
async def get_user_stats(user: User = Depends(get_required_user)):
    """获取用户统计数据"""
    return {
        "total_mix_count": user.total_mix_count,
        "points": user.points,
        "total_points": user.total_points,
        "is_vip": user.is_vip,
        "vip_level": user.vip_level,
        "member_days": (datetime.utcnow() - user.created_at).days
    }


@router.post("/reset-daily-count")
async def reset_daily_count(db: Session = Depends(get_db)):
    """重置所有用户每日使用次数（定时任务调用）"""
    # 这个接口应该加权限保护，这里简化处理
    today = datetime.utcnow().strftime("%Y-%m-%d")
    db.query(User).filter(User.last_use_date != today).update({
        "daily_used_count": 0,
        "last_use_date": today
    })
    db.commit()
    return MessageResponse(success=True, message="已重置每日使用次数")
