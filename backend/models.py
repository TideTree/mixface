"""
数据库模型定义
包含用户、签到、会员、使用记录等
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class User(Base):
    """用户模型"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    avatar = Column(String(500), nullable=True)  # 用户头像URL
    
    # 积分系统
    points = Column(Integer, default=0)  # 当前积分
    total_points = Column(Integer, default=0)  # 累计获得积分
    
    # 会员信息
    is_vip = Column(Boolean, default=False)
    vip_level = Column(Integer, default=0)  # 0=普通用户, 1=月卡, 2=季卡, 3=年卡
    vip_expire_time = Column(DateTime, nullable=True)
    
    # 使用统计
    daily_free_count = Column(Integer, default=3)  # 每日免费次数
    daily_used_count = Column(Integer, default=0)  # 今日已使用次数
    total_mix_count = Column(Integer, default=0)  # 总使用次数
    last_use_date = Column(String(20), nullable=True)  # 最后使用日期
    
    # 微信相关
    openid = Column(String(100), unique=True, nullable=True)  # 微信OpenID
    union_id = Column(String(100), nullable=True)  # 微信UnionID
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # 关系
    check_ins = relationship("CheckIn", back_populates="user")
    mix_records = relationship("MixRecord", back_populates="user")
    vip_records = relationship("UserVIP", back_populates="user")


class CheckIn(Base):
    """签到记录"""
    __tablename__ = "check_ins"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    check_in_date = Column(String(20), nullable=False)  # YYYY-MM-DD 格式
    points_earned = Column(Integer, default=10)  # 本次签到获得积分
    consecutive_days = Column(Integer, default=1)  # 连续签到天数
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="check_ins")


class MixRecord(Base):
    """融合记录"""
    __tablename__ = "mix_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # 允许匿名用户
    preset_id = Column(String(100), nullable=False)
    result_url = Column(String(500), nullable=False)
    user_image_url = Column(String(500), nullable=True)
    
    # AI 评语（多模态模型生成）
    ai_comment = Column(Text, nullable=True)
    ai_score = Column(Float, nullable=True)  # AI 评分 (0-100)
    style_tags = Column(String(500), nullable=True)  # 风格标签，逗号分隔
    
    # 互动数据
    like_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    is_public = Column(Boolean, default=False)  # 是否公开展示
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="mix_records")


class UserVIP(Base):
    """会员购买记录"""
    __tablename__ = "user_vip"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    vip_type = Column(Integer, nullable=False)  # 1=月卡, 2=季卡, 3=年卡
    price = Column(Float, nullable=False)
    
    # 支付信息
    order_no = Column(String(100), unique=True, nullable=False)
    pay_method = Column(String(20), nullable=True)  # wechat/alipay
    pay_status = Column(String(20), default="pending")  # pending/paid/failed
    pay_time = Column(DateTime, nullable=True)
    
    # 有效期
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="vip_records")


class GlobalConfig(Base):
    """全局配置"""
    __tablename__ = "global_config"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(Text, nullable=True)
    description = Column(String(500), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
