"""
Pydantic 模型定义（请求/响应模式）
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ========== 用户相关 ==========
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    avatar: Optional[str]
    points: int
    total_points: int
    is_vip: bool
    vip_level: int
    vip_expire_time: Optional[datetime]
    daily_free_count: int
    daily_used_count: int
    total_mix_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserUpdate(BaseModel):
    username: Optional[str] = None
    avatar: Optional[str] = None


# ========== 签到相关 ==========
class CheckInResponse(BaseModel):
    success: bool
    points_earned: int
    consecutive_days: int
    total_points: int
    message: str


class CheckInHistoryItem(BaseModel):
    check_in_date: str
    points_earned: int
    consecutive_days: int
    
    class Config:
        from_attributes = True


class CheckInStatus(BaseModel):
    today_checked: bool
    consecutive_days: int
    this_month_days: List[str]  # 本月已签到日期列表
    total_check_ins: int


# ========== 会员相关 ==========
class VIPPriceItem(BaseModel):
    type: int
    name: str
    price: float
    original_price: float
    days: int
    daily_uses: int
    features: List[str]


class VIPPurchaseRequest(BaseModel):
    vip_type: int  # 1=月卡, 2=季卡, 3=年卡
    pay_method: str = "wechat"  # wechat/alipay


class VIPPurchaseResponse(BaseModel):
    order_no: str
    pay_url: Optional[str]  # 支付链接
    qr_code: Optional[str]  # 二维码内容
    price: float


class VIPStatusResponse(BaseModel):
    is_vip: bool
    vip_level: int
    vip_level_name: str
    expire_time: Optional[datetime]
    days_remaining: int
    daily_uses: int
    benefits: List[str]


# ========== 融合记录相关 ==========
class MixRecordResponse(BaseModel):
    id: int
    preset_id: str
    result_url: str
    ai_comment: Optional[str]
    ai_score: Optional[float]
    style_tags: Optional[str]
    like_count: int
    share_count: int
    is_public: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class MixResultResponse(BaseModel):
    result_url: str
    ai_comment: Optional[str] = None
    ai_score: Optional[float] = None
    style_tags: Optional[List[str]] = None
    remaining_uses: int
    is_vip_feature: bool = False


# ========== AI 功能相关 ==========
class AIAnalyzeRequest(BaseModel):
    image_url: str


class AIAnalyzeResponse(BaseModel):
    comment: str
    score: float
    tags: List[str]
    suggestions: List[str]


class AIStyleTransferRequest(BaseModel):
    image_url: str
    style: str  # cartoon/oil_painting/sketch/anime/cyberpunk


class AIStyleTransferResponse(BaseModel):
    result_url: str
    style_applied: str


# ========== 排行榜相关 ==========
class LeaderboardItem(BaseModel):
    rank: int
    user_id: int
    username: str
    avatar: Optional[str]
    score: float
    result_url: str


class LeaderboardResponse(BaseModel):
    items: List[LeaderboardItem]
    total: int
    my_rank: Optional[int]


# ========== 通用响应 ==========
class MessageResponse(BaseModel):
    success: bool
    message: str


class PointsResponse(BaseModel):
    points: int
    total_points: int
    history: List[dict]
