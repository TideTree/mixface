"""
应用配置管理
支持环境变量和 .env 文件
"""
import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    # 基础配置
    APP_NAME: str = "MixFace"
    DEBUG: bool = False
    SECRET_KEY: str = "mixface-secret-key-change-in-production-2024"
    
    # 数据库
    DATABASE_URL: str = "sqlite:///./mixface.db"
    
    # JWT 配置
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 天
    
    # HuggingFace API
    HF_API_TOKEN: Optional[str] = None
    
    # 微信小程序配置
    WECHAT_APP_ID: Optional[str] = None
    WECHAT_APP_SECRET: Optional[str] = None
    
    # 支付配置
    WECHAT_PAY_MCH_ID: Optional[str] = None
    WECHAT_PAY_KEY: Optional[str] = None
    ALIPAY_APP_ID: Optional[str] = None
    ALIPAY_PRIVATE_KEY: Optional[str] = None
    
    # 存储配置
    UPLOAD_DIR: str = "uploads"
    RESULT_DIR: str = "results"
    PRESETS_DIR: str = "assets/presets"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    # 用户限制
    FREE_DAILY_USES: int = 3
    VIP_MONTHLY_USES: int = 30
    VIP_QUARTERLY_USES: int = 50
    VIP_YEARLY_USES: int = 100
    
    # CORS
    CORS_ORIGINS: str = "*"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# 全局配置实例
settings = Settings()


# VIP 套餐配置
VIP_PACKAGES = {
    1: {
        "name": "月卡会员",
        "price": 19.9,
        "original_price": 29.9,
        "days": 30,
        "daily_uses": settings.VIP_MONTHLY_USES,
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
        "daily_uses": settings.VIP_QUARTERLY_USES,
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
        "daily_uses": settings.VIP_YEARLY_USES,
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


# 签到积分配置
CHECKIN_POINTS = {
    "base": 10,
    "bonus": {
        3: 5,
        7: 15,
        14: 30,
        30: 100
    }
}
