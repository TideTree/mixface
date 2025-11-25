"""
MixFace 后端主应用
增强版：包含用户系统、会员体系、签到、AI 功能
"""
import os
import cv2
import numpy as np
import mediapipe as mp
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime
import uuid
import shutil
from contextlib import asynccontextmanager

# 导入模块
from database import get_db, init_db
from models import User, MixRecord
from auth import get_current_user
from ai_service import ai_service

# 导入路由
from routers import users, checkin, vip, ai


# 应用生命周期管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库
    init_db()
    print("✅ 数据库已初始化")
    yield
    # 关闭时清理资源
    await ai_service.close()
    print("👋 应用已关闭")


app = FastAPI(
    title="MixFace API",
    description="人脸融合娱乐应用 - 增强版",
    version="2.0.0",
    lifespan=lifespan
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 目录配置
UPLOAD_DIR = "uploads"
RESULT_DIR = "results"
PRESETS_DIR = "assets/presets"

for d in [UPLOAD_DIR, RESULT_DIR, PRESETS_DIR]:
    os.makedirs(d, exist_ok=True)

# 挂载静态文件
app.mount("/assets", StaticFiles(directory="assets"), name="assets")
app.mount("/results", StaticFiles(directory="results"), name="results")

# 注册路由
app.include_router(users.router)
app.include_router(checkin.router)
app.include_router(vip.router)
app.include_router(ai.router)

# MediaPipe 人脸检测初始化
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=True,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5
)


def get_landmarks(image):
    """使用 MediaPipe 提取人脸关键点"""
    h, w = image.shape[:2]
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_image)
    
    if not results.multi_face_landmarks:
        return None
        
    landmarks = results.multi_face_landmarks[0].landmark
    points = []
    for lm in landmarks:
        pt = (int(lm.x * w), int(lm.y * h))
        points.append(pt)
    return np.array(points, np.int32)


def apply_affine_transform(src, srcTri, dstTri, size):
    """应用仿射变换"""
    warpMat = cv2.getAffineTransform(np.float32(srcTri), np.float32(dstTri))
    dst = cv2.warpAffine(
        src, warpMat, (size[0], size[1]), 
        None, flags=cv2.INTER_LINEAR, 
        borderMode=cv2.BORDER_REFLECT_101
    )
    return dst


def morph_triangle(img1, img2, img, t1, t2, t, alpha):
    """三角形区域变形和混合"""
    r1 = cv2.boundingRect(np.float32([t1]))
    r2 = cv2.boundingRect(np.float32([t2]))
    r = cv2.boundingRect(np.float32([t]))

    t1Rect = []
    t2Rect = []
    tRect = []

    for i in range(0, 3):
        tRect.append(((t[i][0] - r[0]), (t[i][1] - r[1])))
        t1Rect.append(((t1[i][0] - r1[0]), (t1[i][1] - r1[1])))
        t2Rect.append(((t2[i][0] - r2[0]), (t2[i][1] - r2[1])))

    mask = np.zeros((r[3], r[2], 3), dtype=np.float32)
    cv2.fillConvexPoly(mask, np.int32(tRect), (1.0, 1.0, 1.0), 16, 0)

    img1Rect = img1[r1[1]:r1[1] + r1[3], r1[0]:r1[0] + r1[2]]
    img2Rect = img2[r2[1]:r2[1] + r2[3], r2[0]:r2[0] + r2[2]]

    size = (r[2], r[3])
    warpImage1 = apply_affine_transform(img1Rect, t1Rect, tRect, size)
    warpImage2 = apply_affine_transform(img2Rect, t2Rect, tRect, size)

    imgRect = (1.0 - alpha) * warpImage1 + alpha * warpImage2

    img[r[1]:r[1]+r[3], r[0]:r[0]+r[2]] = \
        img[r[1]:r[1]+r[3], r[0]:r[0]+r[2]] * (1 - mask) + imgRect * mask


def beautify_face(img, intensity=1.0):
    """人脸美化处理"""
    # 双边滤波 - 保留边缘的同时平滑皮肤
    d = int(9 * intensity)
    sigma_color = int(75 * intensity)
    sigma_space = int(75 * intensity)
    smoothed = cv2.bilateralFilter(img, d, sigma_color, sigma_space)
    
    # 可选：增加对比度和亮度
    alpha = 1.0 + (0.1 * intensity)  # 对比度
    beta = 10 * intensity  # 亮度
    enhanced = cv2.convertScaleAbs(smoothed, alpha=alpha, beta=beta)
    
    return enhanced


# ==================== API 路由 ====================

@app.get("/")
async def root():
    """根路由 - API 信息"""
    return {
        "name": "MixFace API",
        "version": "2.0.0",
        "features": [
            "人脸融合",
            "AI 智能评语",
            "风格迁移",
            "用户系统",
            "会员体系",
            "签到积分"
        ],
        "docs": "/docs"
    }


@app.get("/presets")
def list_presets():
    """获取明星预设列表"""
    files = os.listdir(PRESETS_DIR)
    presets = []
    for f in files:
        if f.lower().endswith(('.png', '.jpg', '.jpeg')):
            presets.append({
                "id": f,
                "url": f"/assets/presets/{f}",
                "name": os.path.splitext(f)[0].replace("_", " ").title()
            })
    return presets


@app.post("/mix")
async def mix_face(
    file: UploadFile = File(...), 
    preset_id: str = Form(...),
    alpha: float = Form(0.5),
    beautify: float = Form(1.0),
    with_ai_comment: bool = Form(False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    人脸融合接口
    
    - file: 用户上传的照片
    - preset_id: 明星预设 ID
    - alpha: 融合程度 (0-1)，默认 0.5
    - beautify: 美颜强度 (0-2)，默认 1.0
    - with_ai_comment: 是否生成 AI 评语
    """
    # 检查使用次数
    today = datetime.utcnow().strftime("%Y-%m-%d")
    
    if user:
        # 重置每日计数
        if user.last_use_date != today:
            user.daily_used_count = 0
            user.last_use_date = today
        
        # 确定每日可用次数
        daily_limit = user.daily_free_count if user.is_vip else 3
        
        if user.daily_used_count >= daily_limit:
            raise HTTPException(
                status_code=429,
                detail=f"今日免费次数已用完（{daily_limit}次），请明天再来或升级会员"
            )
    
    # 保存用户图片
    user_filename = f"{uuid.uuid4()}_{file.filename}"
    user_path = os.path.join(UPLOAD_DIR, user_filename)
    with open(user_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 加载图片
    img1 = cv2.imread(user_path)
    preset_path = os.path.join(PRESETS_DIR, preset_id)
    
    if not os.path.exists(preset_path):
        raise HTTPException(status_code=404, detail="预设明星不存在")
    
    img2 = cv2.imread(preset_path)

    # 调整图片大小
    h1, w1 = img1.shape[:2]
    h2, w2 = img2.shape[:2]
    scale = h1 / h2
    img2 = cv2.resize(img2, (int(w2 * scale), int(h2 * scale)))

    # 获取人脸关键点
    points1 = get_landmarks(img1)
    points2 = get_landmarks(img2)

    if points1 is None or points2 is None:
        raise HTTPException(
            status_code=400, 
            detail="无法检测到人脸，请上传清晰的正脸照片"
        )

    # 计算融合后的关键点
    points_morph = []
    for i in range(len(points1)):
        x = (1 - alpha) * points1[i][0] + alpha * points2[i][0]
        y = (1 - alpha) * points1[i][1] + alpha * points2[i][1]
        points_morph.append((int(x), int(y)))
    
    # Delaunay 三角剖分
    img_morph = np.zeros(img1.shape, dtype=img1.dtype)
    rect = (0, 0, img_morph.shape[1], img_morph.shape[0])
    subdiv = cv2.Subdiv2D(rect)
    
    h, w = img_morph.shape[:2]
    for p in points_morph:
        if 0 <= p[0] < w and 0 <= p[1] < h:
            try:
                subdiv.insert(p)
            except:
                pass

    triangleList = subdiv.getTriangleList()
    
    # 构建三角形索引
    delaunay_tri = []
    for t in triangleList:
        pts = [(t[0], t[1]), (t[2], t[3]), (t[4], t[5])]
        indices = []
        for pt in pts:
            for i, v_pt in enumerate(points_morph):
                dist = abs(pt[0] - v_pt[0]) + abs(pt[1] - v_pt[1])
                if dist < 1.0:
                    indices.append(i)
                    break
        
        if len(indices) == 3:
            delaunay_tri.append(indices)

    # 执行变形融合
    img_morph = np.copy(img1)
    for indices in delaunay_tri:
        t1 = [points1[indices[0]], points1[indices[1]], points1[indices[2]]]
        t2 = [points2[indices[0]], points2[indices[1]], points2[indices[2]]]
        t = [points_morph[indices[0]], points_morph[indices[1]], points_morph[indices[2]]]
        morph_triangle(img1, img2, img_morph, t1, t2, t, alpha)

    # 美化处理
    if beautify > 0:
        final_res = beautify_face(img_morph, beautify)
    else:
        final_res = img_morph

    # 保存结果
    res_filename = f"mix_{uuid.uuid4()}.jpg"
    res_path = os.path.join(RESULT_DIR, res_filename)
    cv2.imwrite(res_path, final_res)

    # 更新用户数据
    remaining_uses = 0
    if user:
        user.daily_used_count += 1
        user.total_mix_count += 1
        daily_limit = user.daily_free_count if user.is_vip else 3
        remaining_uses = max(0, daily_limit - user.daily_used_count)
        
        # 保存融合记录
        record = MixRecord(
            user_id=user.id,
            preset_id=preset_id,
            result_url=f"/results/{res_filename}",
            user_image_url=f"/uploads/{user_filename}"
        )
        db.add(record)
        db.commit()
    
    # AI 评语（可选）
    ai_comment = None
    ai_score = None
    style_tags = None
    
    if with_ai_comment:
        try:
            analysis = await ai_service.analyze_face_image(res_path)
            ai_comment = analysis.get("comment")
            ai_score = analysis.get("score")
            style_tags = analysis.get("tags")
            
            # 更新记录
            if user and record:
                record.ai_comment = ai_comment
                record.ai_score = ai_score
                record.style_tags = ",".join(style_tags) if style_tags else None
                db.commit()
        except Exception as e:
            print(f"AI analysis error: {e}")

    return {
        "result_url": f"/results/{res_filename}",
        "ai_comment": ai_comment,
        "ai_score": ai_score,
        "style_tags": style_tags,
        "remaining_uses": remaining_uses,
        "is_vip": user.is_vip if user else False
    }


@app.get("/api/records")
async def get_mix_records(
    limit: int = 20,
    offset: int = 0,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的融合历史记录"""
    if not user:
        raise HTTPException(status_code=401, detail="请先登录")
    
    records = db.query(MixRecord).filter(
        MixRecord.user_id == user.id
    ).order_by(MixRecord.created_at.desc()).offset(offset).limit(limit).all()
    
    total = db.query(MixRecord).filter(MixRecord.user_id == user.id).count()
    
    return {
        "records": [
            {
                "id": r.id,
                "preset_id": r.preset_id,
                "result_url": r.result_url,
                "ai_comment": r.ai_comment,
                "ai_score": r.ai_score,
                "created_at": r.created_at.isoformat()
            }
            for r in records
        ],
        "total": total,
        "has_more": offset + limit < total
    }


@app.get("/api/leaderboard")
async def get_leaderboard(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取排行榜（按 AI 评分）"""
    records = db.query(MixRecord).filter(
        MixRecord.ai_score.isnot(None),
        MixRecord.is_public == True
    ).order_by(MixRecord.ai_score.desc()).limit(limit).all()
    
    leaderboard = []
    for i, r in enumerate(records):
        user = db.query(User).filter(User.id == r.user_id).first()
        leaderboard.append({
            "rank": i + 1,
            "user_id": r.user_id,
            "username": user.username if user else "匿名用户",
            "avatar": user.avatar if user else None,
            "score": r.ai_score,
            "result_url": r.result_url
        })
    
    return {"leaderboard": leaderboard}


@app.get("/api/stats")
async def get_global_stats(db: Session = Depends(get_db)):
    """获取全局统计数据"""
    total_users = db.query(User).count()
    total_mixes = db.query(MixRecord).count()
    
    return {
        "total_users": total_users,
        "total_mixes": total_mixes,
        "presets_count": len(os.listdir(PRESETS_DIR))
    }


# 微信小程序专用接口
@app.post("/api/wechat/login")
async def wechat_login(code: str, db: Session = Depends(get_db)):
    """微信小程序登录"""
    # TODO: 调用微信接口获取 openid
    # 这里是模拟实现
    from auth import create_access_token
    
    # 模拟获取 openid
    openid = f"wx_{code}_{uuid.uuid4().hex[:8]}"
    
    # 查找或创建用户
    user = db.query(User).filter(User.openid == openid).first()
    
    if not user:
        user = User(
            username=f"微信用户_{uuid.uuid4().hex[:6]}",
            email=f"{openid}@wechat.mixface.com",
            hashed_password="",  # 微信用户无密码
            openid=openid,
            points=30,  # 新用户奖励
            total_points=30
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # 生成 token
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "points": user.points,
            "is_vip": user.is_vip
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
