"""
AI 服务模块 - 接入 HuggingFace 多模态模型
支持：
- BLIP-2: 图像描述和评价
- Stable Diffusion: 风格迁移
- 多模态 LLM: 智能对话和评语生成
"""
import os
import base64
import httpx
import asyncio
from typing import Optional, List, Dict, Any
from PIL import Image
import io
import json

# HuggingFace API 配置
HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")
HF_API_URL = "https://api-inference.huggingface.co/models"

# 模型配置
MODELS = {
    # 图像描述和分析（多模态）
    "image_caption": "Salesforce/blip2-opt-2.7b",
    # 视觉问答
    "vqa": "Salesforce/blip-vqa-large",
    # 风格迁移
    "style_transfer": "stabilityai/stable-diffusion-xl-base-1.0",
    # 图像生成
    "image_gen": "stabilityai/stable-diffusion-xl-base-1.0",
    # 文本生成（评语）
    "text_gen": "meta-llama/Meta-Llama-3-8B-Instruct",
    # 图像分割（人脸）
    "face_segment": "facebook/sam-vit-base",
}

# 风格配置
STYLE_PROMPTS = {
    "cartoon": "cartoon style, disney pixar style, vibrant colors, smooth shading",
    "oil_painting": "oil painting style, impressionist, thick brush strokes, artistic",
    "sketch": "pencil sketch, black and white, detailed line art, hand drawn",
    "anime": "anime style, japanese animation, big eyes, colorful, manga",
    "cyberpunk": "cyberpunk style, neon lights, futuristic, high tech, dark atmosphere",
    "watercolor": "watercolor painting, soft colors, artistic, dreamy, fluid",
    "3d_render": "3D rendered, photorealistic, cinema 4d, octane render",
    "vintage": "vintage photo, retro style, film grain, nostalgic, sepia tones"
}

# 评语模板
COMMENT_TEMPLATES = {
    "high_score": [
        "哇！融合效果堪称完美！你和{celebrity}的气质简直绝配，颜值爆表！✨",
        "太惊艳了！这融合效果仿佛你们是失散多年的双胞胎！{score}分实至名归！🌟",
        "不愧是天选之子！和{celebrity}融合后的你简直就是行走的画报封面！💫"
    ],
    "medium_score": [
        "效果不错哦！你和{celebrity}的融合有种独特的魅力，{tags}的气质很搭配！👍",
        "融合得挺自然的！{celebrity}的一些特质和你的五官融合得恰到好处~",
        "有点意思！这种{tags}的风格和{celebrity}的气场产生了奇妙的化学反应！"
    ],
    "low_score": [
        "这次融合...额...也许换张照片效果会更好？建议试试正脸清晰的照片哦~ 📸",
        "AI努力了！但可能光线或角度的原因，建议重新来一张！加油！💪"
    ]
}


class AIService:
    """AI 服务类"""
    
    def __init__(self):
        self.api_token = HF_API_TOKEN
        self.headers = {"Authorization": f"Bearer {self.api_token}"} if self.api_token else {}
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def _call_hf_api(
        self, 
        model: str, 
        payload: Dict[str, Any],
        content_type: str = "application/json"
    ) -> Any:
        """调用 HuggingFace API"""
        url = f"{HF_API_URL}/{model}"
        
        try:
            if content_type == "application/json":
                response = await self.client.post(
                    url, 
                    json=payload, 
                    headers=self.headers
                )
            else:
                response = await self.client.post(
                    url,
                    data=payload,
                    headers={**self.headers, "Content-Type": content_type}
                )
            
            if response.status_code == 200:
                return response.json() if "json" in response.headers.get("content-type", "") else response.content
            elif response.status_code == 503:
                # 模型加载中，等待重试
                await asyncio.sleep(10)
                return await self._call_hf_api(model, payload, content_type)
            else:
                print(f"HF API Error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            print(f"HF API Exception: {e}")
            return None
    
    async def analyze_face_image(self, image_path: str) -> Dict[str, Any]:
        """分析人脸图像，生成描述和评分"""
        try:
            # 读取图像
            with open(image_path, "rb") as f:
                image_data = f.read()
            
            image_b64 = base64.b64encode(image_data).decode()
            
            # 如果有 API token，使用 HuggingFace API
            if self.api_token:
                # 使用 BLIP-2 生成图像描述
                caption_result = await self._call_hf_api(
                    MODELS["image_caption"],
                    {"inputs": image_b64}
                )
                
                if caption_result and isinstance(caption_result, list):
                    description = caption_result[0].get("generated_text", "")
                else:
                    description = ""
            else:
                # 无 API，使用本地分析
                description = await self._local_image_analysis(image_path)
            
            # 基于图像分析计算分数和生成评语
            result = self._generate_face_analysis(description, image_path)
            return result
            
        except Exception as e:
            print(f"Face analysis error: {e}")
            return self._get_fallback_analysis()
    
    async def _local_image_analysis(self, image_path: str) -> str:
        """本地图像分析（无 API 时的备选方案）"""
        try:
            import cv2
            import numpy as np
            
            img = cv2.imread(image_path)
            if img is None:
                return "image analysis failed"
            
            # 简单分析图像特征
            brightness = np.mean(img)
            contrast = np.std(img)
            
            # 检测肤色区域
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            skin_mask = cv2.inRange(hsv, (0, 20, 70), (20, 255, 255))
            skin_ratio = np.sum(skin_mask > 0) / skin_mask.size
            
            features = []
            if brightness > 120:
                features.append("bright")
            if contrast > 60:
                features.append("high contrast")
            if skin_ratio > 0.2:
                features.append("clear face")
            
            return " ".join(features) if features else "portrait"
            
        except Exception as e:
            return "portrait"
    
    def _generate_face_analysis(self, description: str, image_path: str) -> Dict[str, Any]:
        """基于描述生成分析结果"""
        import random
        
        # 分析描述提取特征
        tags = []
        positive_words = ["beautiful", "handsome", "attractive", "clear", "bright", "smile", "good"]
        negative_words = ["blur", "dark", "unclear", "low quality"]
        
        desc_lower = description.lower()
        
        # 计算基础分数
        base_score = 70
        
        for word in positive_words:
            if word in desc_lower:
                base_score += 5
                tags.append(word)
        
        for word in negative_words:
            if word in desc_lower:
                base_score -= 10
        
        # 添加随机波动
        score = min(100, max(30, base_score + random.randint(-5, 10)))
        
        # 选择标签
        all_tags = ["阳光", "清新", "甜美", "帅气", "气质", "自然", "精致", "活力", "温柔", "魅力"]
        if not tags:
            tags = random.sample(all_tags, min(3, len(all_tags)))
        else:
            tags = [self._translate_tag(t) for t in tags[:3]]
        
        # 生成评语
        if score >= 85:
            template = random.choice(COMMENT_TEMPLATES["high_score"])
        elif score >= 60:
            template = random.choice(COMMENT_TEMPLATES["medium_score"])
        else:
            template = random.choice(COMMENT_TEMPLATES["low_score"])
        
        comment = template.format(
            celebrity="明星",
            score=score,
            tags="、".join(tags)
        )
        
        return {
            "description": description,
            "score": score,
            "tags": tags,
            "comment": comment,
            "suggestions": self._get_suggestions(score)
        }
    
    def _translate_tag(self, tag: str) -> str:
        """翻译标签"""
        translations = {
            "beautiful": "美丽",
            "handsome": "帅气",
            "attractive": "有魅力",
            "clear": "清晰",
            "bright": "明亮",
            "smile": "甜美笑容",
            "good": "好看"
        }
        return translations.get(tag, tag)
    
    def _get_suggestions(self, score: float) -> List[str]:
        """获取改进建议"""
        if score >= 85:
            return ["效果已经很棒了！", "可以尝试其他明星模板", "分享给朋友看看吧！"]
        elif score >= 60:
            return ["尝试使用更清晰的正脸照片", "确保光线充足均匀", "可以试试其他明星模板"]
        else:
            return ["建议使用清晰的正脸照片", "避免逆光或过暗的环境", "确保脸部无遮挡"]
    
    def _get_fallback_analysis(self) -> Dict[str, Any]:
        """获取默认分析结果"""
        import random
        return {
            "description": "portrait image",
            "score": random.randint(65, 85),
            "tags": ["自然", "清新", "活力"],
            "comment": "融合效果不错！你和明星的气质挺搭配的~",
            "suggestions": ["可以尝试其他明星模板", "分享给朋友看看吧！"]
        }
    
    async def style_transfer(
        self, 
        image_path: str, 
        style: str,
        user_is_vip: bool = False
    ) -> Optional[str]:
        """风格迁移 - 将图像转换为不同艺术风格"""
        if style not in STYLE_PROMPTS:
            return None
        
        if not self.api_token:
            # 无 API 时使用本地滤镜效果
            return await self._local_style_transfer(image_path, style)
        
        try:
            # 读取图像
            with open(image_path, "rb") as f:
                image_data = f.read()
            
            # 构建提示词
            prompt = f"transform this portrait into {STYLE_PROMPTS[style]}, maintain face features"
            
            # 使用 img2img 端点
            payload = {
                "inputs": prompt,
                "parameters": {
                    "negative_prompt": "ugly, deformed, blurry, low quality",
                    "num_inference_steps": 30 if user_is_vip else 20,
                    "guidance_scale": 7.5
                }
            }
            
            result = await self._call_hf_api(MODELS["style_transfer"], payload)
            
            if result and isinstance(result, bytes):
                # 保存结果图像
                import uuid
                output_path = f"results/style_{uuid.uuid4().hex}.png"
                with open(output_path, "wb") as f:
                    f.write(result)
                return output_path
            
            return None
            
        except Exception as e:
            print(f"Style transfer error: {e}")
            return await self._local_style_transfer(image_path, style)
    
    async def _local_style_transfer(self, image_path: str, style: str) -> Optional[str]:
        """本地风格迁移（使用 OpenCV 滤镜）"""
        try:
            import cv2
            import numpy as np
            import uuid
            
            img = cv2.imread(image_path)
            if img is None:
                return None
            
            if style == "cartoon":
                # 卡通化效果
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                gray = cv2.medianBlur(gray, 5)
                edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)
                color = cv2.bilateralFilter(img, 9, 300, 300)
                result = cv2.bitwise_and(color, color, mask=edges)
                
            elif style == "sketch":
                # 素描效果
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                inv_gray = 255 - gray
                blur = cv2.GaussianBlur(inv_gray, (21, 21), 0)
                result = cv2.divide(gray, 255 - blur, scale=256)
                result = cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)
                
            elif style == "oil_painting":
                # 油画效果
                result = cv2.xphoto.oilPainting(img, 7, 1) if hasattr(cv2, 'xphoto') else cv2.stylization(img, sigma_s=60, sigma_r=0.6)
                
            elif style == "watercolor":
                # 水彩效果
                result = cv2.stylization(img, sigma_s=60, sigma_r=0.5)
                
            elif style == "vintage":
                # 复古效果
                result = cv2.applyColorMap(img, cv2.COLORMAP_AUTUMN)
                result = cv2.addWeighted(img, 0.7, result, 0.3, 0)
                
            elif style == "cyberpunk":
                # 赛博朋克效果
                hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
                hsv[:, :, 0] = (hsv[:, :, 0] + 90) % 180
                hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.5, 0, 255).astype(np.uint8)
                result = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
                result = cv2.addWeighted(result, 1.2, np.zeros(result.shape, result.dtype), 0, 10)
                
            else:
                result = img
            
            output_path = f"results/style_{uuid.uuid4().hex}.jpg"
            cv2.imwrite(output_path, result)
            return output_path
            
        except Exception as e:
            print(f"Local style transfer error: {e}")
            return None
    
    async def generate_ai_comment(
        self, 
        celebrity_name: str,
        score: float,
        tags: List[str]
    ) -> str:
        """使用 LLM 生成个性化评语"""
        if not self.api_token:
            return self._get_template_comment(celebrity_name, score, tags)
        
        try:
            prompt = f"""你是一个有趣的AI助手，请用轻松幽默的语气，为用户和{celebrity_name}的人脸融合照片生成一句有创意的评语。
融合效果评分: {score}/100
风格标签: {', '.join(tags)}
要求：
1. 评语要有趣、正能量
2. 可以适当使用表情符号
3. 不超过50个字
4. 如果分数高，要更加夸张赞美
5. 如果分数低，要温柔鼓励"""

            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 100,
                    "temperature": 0.8,
                    "top_p": 0.9
                }
            }
            
            result = await self._call_hf_api(MODELS["text_gen"], payload)
            
            if result and isinstance(result, list) and len(result) > 0:
                return result[0].get("generated_text", "").strip()
            
            return self._get_template_comment(celebrity_name, score, tags)
            
        except Exception as e:
            print(f"AI comment generation error: {e}")
            return self._get_template_comment(celebrity_name, score, tags)
    
    def _get_template_comment(self, celebrity_name: str, score: float, tags: List[str]) -> str:
        """获取模板评语"""
        import random
        
        if score >= 85:
            templates = COMMENT_TEMPLATES["high_score"]
        elif score >= 60:
            templates = COMMENT_TEMPLATES["medium_score"]
        else:
            templates = COMMENT_TEMPLATES["low_score"]
        
        return random.choice(templates).format(
            celebrity=celebrity_name,
            score=int(score),
            tags="、".join(tags) if tags else "独特"
        )
    
    def get_available_styles(self, is_vip: bool = False) -> List[Dict[str, str]]:
        """获取可用的风格列表"""
        all_styles = [
            {"id": "cartoon", "name": "卡通风格", "icon": "🎨", "vip_only": False},
            {"id": "sketch", "name": "素描风格", "icon": "✏️", "vip_only": False},
            {"id": "oil_painting", "name": "油画风格", "icon": "🖼️", "vip_only": True},
            {"id": "anime", "name": "动漫风格", "icon": "🌸", "vip_only": True},
            {"id": "watercolor", "name": "水彩风格", "icon": "💧", "vip_only": True},
            {"id": "cyberpunk", "name": "赛博朋克", "icon": "🌃", "vip_only": True},
            {"id": "3d_render", "name": "3D渲染", "icon": "🎮", "vip_only": True},
            {"id": "vintage", "name": "复古风格", "icon": "📷", "vip_only": True}
        ]
        
        if is_vip:
            return all_styles
        else:
            return [s for s in all_styles if not s["vip_only"]]
    
    async def close(self):
        """关闭客户端"""
        await self.client.aclose()


# 全局 AI 服务实例
ai_service = AIService()
