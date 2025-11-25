"""
会员系统 API 路由
会员套餐、购买、状态查询
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid
from typing import List

from database import get_db
from models import User, UserVIP
from auth import get_required_user
from schemas import (
    VIPPriceItem,
    VIPPurchaseRequest,
    VIPPurchaseResponse,
    VIPStatusResponse,
    MessageResponse
)

router = APIRouter(prefix="/api/vip", tags=["会员"])

# 会员套餐配置
VIP_PACKAGES = {
    1: {
        "name": "月卡会员",
        "price": 19.9,
        "original_price": 29.9,
        "days": 30,
        "daily_uses": 30,
        "features": [
            "每日30次高清融合",
            "AI智能评语",
            "专属VIP标识",
            "优先处理队列",
            "无水印下载"
        ]
    },
    2: {
        "name": "季卡会员",
        "price": 49.9,
        "original_price": 89.7,
        "days": 90,
        "daily_uses": 50,
        "features": [
            "每日50次高清融合",
            "AI智能评语",
            "AI风格迁移(5种)",
            "专属VIP标识",
            "优先处理队列",
            "无水印下载",
            "专属明星模板"
        ]
    },
    3: {
        "name": "年卡会员",
        "price": 149.9,
        "original_price": 358.8,
        "days": 365,
        "daily_uses": 100,
        "features": [
            "每日100次高清融合",
            "AI智能评语",
            "AI风格迁移(全部)",
            "专属VIP标识",
            "优先处理队列",
            "无水印下载",
            "专属明星模板",
            "新功能抢先体验",
            "专属客服支持"
        ]
    }
}


@router.get("/packages", response_model=List[VIPPriceItem])
async def get_vip_packages():
    """获取会员套餐列表"""
    packages = []
    for vip_type, config in VIP_PACKAGES.items():
        packages.append(VIPPriceItem(
            type=vip_type,
            name=config["name"],
            price=config["price"],
            original_price=config["original_price"],
            days=config["days"],
            daily_uses=config["daily_uses"],
            features=config["features"]
        ))
    return packages


@router.get("/status", response_model=VIPStatusResponse)
async def get_vip_status(user: User = Depends(get_required_user)):
    """获取当前会员状态"""
    vip_level_names = {
        0: "普通用户",
        1: "月卡会员",
        2: "季卡会员",
        3: "年卡会员"
    }
    
    days_remaining = 0
    if user.is_vip and user.vip_expire_time:
        delta = user.vip_expire_time - datetime.utcnow()
        days_remaining = max(0, delta.days)
    
    daily_uses = 3  # 普通用户每日3次
    if user.is_vip and user.vip_level in VIP_PACKAGES:
        daily_uses = VIP_PACKAGES[user.vip_level]["daily_uses"]
    
    benefits = []
    if user.is_vip and user.vip_level in VIP_PACKAGES:
        benefits = VIP_PACKAGES[user.vip_level]["features"]
    else:
        benefits = ["每日3次免费融合", "基础美颜效果"]
    
    return VIPStatusResponse(
        is_vip=user.is_vip,
        vip_level=user.vip_level,
        vip_level_name=vip_level_names.get(user.vip_level, "普通用户"),
        expire_time=user.vip_expire_time,
        days_remaining=days_remaining,
        daily_uses=daily_uses,
        benefits=benefits
    )


@router.post("/purchase", response_model=VIPPurchaseResponse)
async def purchase_vip(
    request: VIPPurchaseRequest,
    user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """购买会员"""
    if request.vip_type not in VIP_PACKAGES:
        raise HTTPException(status_code=400, detail="无效的会员套餐")
    
    package = VIP_PACKAGES[request.vip_type]
    order_no = f"VIP{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:8].upper()}"
    
    # 创建订单记录
    vip_order = UserVIP(
        user_id=user.id,
        vip_type=request.vip_type,
        price=package["price"],
        order_no=order_no,
        pay_method=request.pay_method,
        pay_status="pending"
    )
    db.add(vip_order)
    db.commit()
    
    # TODO: 实际对接支付接口（微信支付/支付宝）
    # 这里返回模拟的支付信息
    pay_url = f"https://pay.example.com/order/{order_no}"
    qr_code = f"weixin://wxpay/bizpayurl?pr={order_no}"
    
    return VIPPurchaseResponse(
        order_no=order_no,
        pay_url=pay_url,
        qr_code=qr_code,
        price=package["price"]
    )


@router.post("/callback")
async def payment_callback(
    order_no: str,
    pay_status: str,  # paid/failed
    db: Session = Depends(get_db)
):
    """支付回调（实际应有签名验证）"""
    order = db.query(UserVIP).filter(UserVIP.order_no == order_no).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    if order.pay_status == "paid":
        return MessageResponse(success=True, message="订单已处理")
    
    if pay_status == "paid":
        order.pay_status = "paid"
        order.pay_time = datetime.utcnow()
        
        # 计算会员有效期
        package = VIP_PACKAGES[order.vip_type]
        user = db.query(User).filter(User.id == order.user_id).first()
        
        # 如果用户当前有会员，叠加时长
        if user.is_vip and user.vip_expire_time and user.vip_expire_time > datetime.utcnow():
            start_time = user.vip_expire_time
        else:
            start_time = datetime.utcnow()
        
        end_time = start_time + timedelta(days=package["days"])
        
        order.start_time = start_time
        order.end_time = end_time
        
        # 更新用户会员状态
        user.is_vip = True
        user.vip_level = max(user.vip_level, order.vip_type)
        user.vip_expire_time = end_time
        user.daily_free_count = package["daily_uses"]
        
        db.commit()
        
        return MessageResponse(success=True, message="会员开通成功")
    else:
        order.pay_status = "failed"
        db.commit()
        return MessageResponse(success=False, message="支付失败")


@router.post("/use-points")
async def use_points_for_vip(
    days: int = 7,
    user: User = Depends(get_required_user),
    db: Session = Depends(get_db)
):
    """使用积分兑换会员"""
    points_needed = days * 20  # 每天20积分
    
    if user.points < points_needed:
        raise HTTPException(
            status_code=400, 
            detail=f"积分不足，需要 {points_needed} 积分，当前 {user.points} 积分"
        )
    
    # 扣除积分
    user.points -= points_needed
    
    # 延长会员
    if user.is_vip and user.vip_expire_time and user.vip_expire_time > datetime.utcnow():
        user.vip_expire_time += timedelta(days=days)
    else:
        user.is_vip = True
        user.vip_level = max(user.vip_level, 1)
        user.vip_expire_time = datetime.utcnow() + timedelta(days=days)
        user.daily_free_count = VIP_PACKAGES[1]["daily_uses"]
    
    db.commit()
    db.refresh(user)
    
    return {
        "success": True,
        "message": f"成功兑换 {days} 天会员",
        "points_used": points_needed,
        "remaining_points": user.points,
        "expire_time": user.vip_expire_time
    }
