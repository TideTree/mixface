"""
AI 功能 API 路由
图像分析、风格迁移、AI 评语
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional, List
import os
import uuid
import shutil

from database import get_db
from models import User
from auth import get_current_user, get_required_user
from ai_service import ai_service
from schemas import (
    AIAnalyzeResponse,
    AIStyleTransferRequest,
    AIStyleTransferResponse
)

router = APIRouter(prefix="/api/ai", tags=["AI功能"])

UPLOAD_DIR = "uploads"


@router.get("/styles")
async def get_available_styles(user: Optional[User] = Depends(get_current_user)):
    """获取可用的风格迁移样式"""
    is_vip = user.is_vip if user else False
    styles = ai_service.get_available_styles(is_vip)
    return {
        "styles": styles,
        "is_vip": is_vip
    }


@router.post("/analyze")
async def analyze_image(
    file: UploadFile = File(...),
    user: Optional[User] = Depends(get_current_user)
):
    """分析图像，生成评分和评语"""
    # 保存上传的图片
    filename = f"{uuid.uuid4()}_{file.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # 调用 AI 分析
        result = await ai_service.analyze_face_image(filepath)
        
        return {
            "success": True,
            "score": result["score"],
            "tags": result["tags"],
            "comment": result["comment"],
            "suggestions": result["suggestions"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")
    finally:
        # 清理临时文件
        if os.path.exists(filepath):
            os.remove(filepath)


@router.post("/style-transfer")
async def style_transfer(
    file: UploadFile = File(...),
    style: str = "cartoon",
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """风格迁移"""
    is_vip = user.is_vip if user else False
    
    # 检查风格是否可用
    available_styles = ai_service.get_available_styles(is_vip)
    style_ids = [s["id"] for s in available_styles]
    
    if style not in style_ids:
        # 检查是否是 VIP 专属风格
        all_styles = ai_service.get_available_styles(True)
        all_style_ids = [s["id"] for s in all_styles]
        
        if style in all_style_ids:
            raise HTTPException(
                status_code=403, 
                detail="该风格为VIP专属，请开通会员后使用"
            )
        else:
            raise HTTPException(status_code=400, detail="不支持的风格")
    
    # 保存上传的图片
    filename = f"{uuid.uuid4()}_{file.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # 执行风格迁移
        result_path = await ai_service.style_transfer(filepath, style, is_vip)
        
        if not result_path:
            raise HTTPException(status_code=500, detail="风格迁移处理失败")
        
        return {
            "success": True,
            "result_url": f"/results/{os.path.basename(result_path)}",
            "style_applied": style
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")
    finally:
        # 清理临时文件
        if os.path.exists(filepath):
            os.remove(filepath)


@router.post("/generate-comment")
async def generate_ai_comment(
    celebrity_name: str = "明星",
    score: float = 80,
    tags: str = "自然,清新",
    user: Optional[User] = Depends(get_current_user)
):
    """生成 AI 评语"""
    tag_list = [t.strip() for t in tags.split(",") if t.strip()]
    
    comment = await ai_service.generate_ai_comment(
        celebrity_name=celebrity_name,
        score=score,
        tags=tag_list
    )
    
    return {
        "success": True,
        "comment": comment
    }


@router.get("/models-info")
async def get_models_info():
    """获取当前使用的 AI 模型信息"""
    return {
        "image_analysis": "Salesforce/blip2-opt-2.7b",
        "style_transfer": "stabilityai/stable-diffusion-xl-base-1.0 / OpenCV滤镜",
        "text_generation": "meta-llama/Meta-Llama-3-8B-Instruct / 模板生成",
        "note": "实际使用的模型取决于 HF_API_TOKEN 环境变量是否配置"
    }
