"""
签到系统 API 路由
每日签到、连续签到奖励、签到日历
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List

from database import get_db
from models import User, CheckIn
from auth import get_required_user
from schemas import CheckInResponse, CheckInStatus, CheckInHistoryItem

router = APIRouter(prefix="/api/checkin", tags=["签到"])

# 签到积分配置
BASE_POINTS = 10  # 基础积分
CONSECUTIVE_BONUS = {
    3: 5,    # 连续3天额外+5
    7: 15,   # 连续7天额外+15
    14: 30,  # 连续14天额外+30
    30: 100, # 连续30天额外+100
}


def calculate_points(consecutive_days: int) -> int:
    """计算签到积分"""
    points = BASE_POINTS
    
    # 连续签到奖励
    for days, bonus in CONSECUTIVE_BONUS.items():
        if consecutive_days >= days:
            points = BASE_POINTS + bonus
    
    return points


@router.post("/", response_model=CheckInResponse)
async def daily_checkin(
    user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """每日签到"""
    today = datetime.utcnow().strftime("%Y-%m-%d")
    yesterday = (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    # 检查今日是否已签到
    today_checkin = db.query(CheckIn).filter(
        CheckIn.user_id == user.id,
        CheckIn.check_in_date == today
    ).first()
    
    if today_checkin:
        raise HTTPException(
            status_code=400,
            detail="今日已签到，明天再来吧！"
        )
    
    # 检查昨日是否签到，计算连续天数
    yesterday_checkin = db.query(CheckIn).filter(
        CheckIn.user_id == user.id,
        CheckIn.check_in_date == yesterday
    ).first()
    
    if yesterday_checkin:
        consecutive_days = yesterday_checkin.consecutive_days + 1
    else:
        consecutive_days = 1
    
    # 计算本次获得积分
    points_earned = calculate_points(consecutive_days)
    
    # 创建签到记录
    checkin = CheckIn(
        user_id=user.id,
        check_in_date=today,
        points_earned=points_earned,
        consecutive_days=consecutive_days
    )
    db.add(checkin)
    
    # 更新用户积分
    user.points += points_earned
    user.total_points += points_earned
    
    db.commit()
    db.refresh(user)
    
    # 构建消息
    message = f"签到成功！获得 {points_earned} 积分"
    if consecutive_days in CONSECUTIVE_BONUS:
        message += f"（连续签到 {consecutive_days} 天奖励）"
    
    return CheckInResponse(
        success=True,
        points_earned=points_earned,
        consecutive_days=consecutive_days,
        total_points=user.points,
        message=message
    )


@router.get("/status", response_model=CheckInStatus)
async def get_checkin_status(
    user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """获取签到状态"""
    today = datetime.utcnow().strftime("%Y-%m-%d")
    
    # 今日是否已签到
    today_checked = db.query(CheckIn).filter(
        CheckIn.user_id == user.id,
        CheckIn.check_in_date == today
    ).first() is not None
    
    # 当前连续签到天数
    if today_checked:
        latest = db.query(CheckIn).filter(
            CheckIn.user_id == user.id,
            CheckIn.check_in_date == today
        ).first()
        consecutive_days = latest.consecutive_days if latest else 0
    else:
        yesterday = (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%d")
        latest = db.query(CheckIn).filter(
            CheckIn.user_id == user.id,
            CheckIn.check_in_date == yesterday
        ).first()
        consecutive_days = latest.consecutive_days if latest else 0
    
    # 本月签到日期列表
    month_start = datetime.utcnow().replace(day=1).strftime("%Y-%m-")
    month_checkins = db.query(CheckIn).filter(
        CheckIn.user_id == user.id,
        CheckIn.check_in_date.like(f"{month_start}%")
    ).all()
    this_month_days = [c.check_in_date for c in month_checkins]
    
    # 总签到次数
    total_check_ins = db.query(CheckIn).filter(
        CheckIn.user_id == user.id
    ).count()
    
    return CheckInStatus(
        today_checked=today_checked,
        consecutive_days=consecutive_days,
        this_month_days=this_month_days,
        total_check_ins=total_check_ins
    )


@router.get("/history", response_model=List[CheckInHistoryItem])
async def get_checkin_history(
    limit: int = 30,
    user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """获取签到历史"""
    history = db.query(CheckIn).filter(
        CheckIn.user_id == user.id
    ).order_by(CheckIn.created_at.desc()).limit(limit).all()
    
    return [CheckInHistoryItem.model_validate(h) for h in history]


@router.get("/calendar")
async def get_checkin_calendar(
    year: int = None,
    month: int = None,
    user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """获取签到日历数据"""
    if year is None:
        year = datetime.utcnow().year
    if month is None:
        month = datetime.utcnow().month
    
    # 查询该月所有签到
    month_prefix = f"{year}-{month:02d}"
    checkins = db.query(CheckIn).filter(
        CheckIn.user_id == user.id,
        CheckIn.check_in_date.like(f"{month_prefix}%")
    ).all()
    
    # 构建日历数据
    calendar_data = {}
    for c in checkins:
        day = int(c.check_in_date.split("-")[2])
        calendar_data[day] = {
            "checked": True,
            "points": c.points_earned,
            "consecutive": c.consecutive_days
        }
    
    return {
        "year": year,
        "month": month,
        "days": calendar_data,
        "total_this_month": len(checkins)
    }
