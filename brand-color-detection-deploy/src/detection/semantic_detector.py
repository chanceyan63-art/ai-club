"""
语义检测模块 - 使用 CLIP 模型理解图像的品牌感觉
"""

import torch
import numpy as np
from PIL import Image
from typing import List, Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class SemanticDetector:
    """CLIP 语义检测器"""

    def __init__(self, model_name: str = "openai/clip-vit-base-patch32", device: Optional[str] = None):
        """
        初始化 CLIP 模型

        Args:
            model_name: CLIP 模型名称
            device: 设备 ('cuda', 'cpu' 或 None 自动检测)
        """
        self.model_name = model_name

        # 自动检测设备
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        logger.info(f"使用设备: {self.device}")

        # 延迟加载模型（节省启动时间）
        self.model = None
        self.processor = None

    def _load_model(self):
        """延迟加载 CLIP 模型"""
        if self.model is not None:
            return

        try:
            from transformers import CLIPProcessor, CLIPModel

            logger.info(f"正在加载 CLIP 模型: {self.model_name}")
            self.processor = CLIPProcessor.from_pretrained(self.model_name)
            self.model = CLIPModel.from_pretrained(self.model_name)
            self.model.to(self.device)
            self.model.eval()
            logger.info("CLIP 模型加载成功")

        except Exception as e:
            logger.error(f"CLIP 模型加载失败: {e}")
            raise

    def describe_image(self, image: Image.Image) -> str:
        """
        使用 CLIP 生成图像描述

        Args:
            image: PIL Image 对象

        Returns:
            图像内容描述
        """
        self._load_model()

        try:
            # 预定义的描述候选
            descriptions = [
                "a product photo with clean background",
                "a technology product advertisement",
                "a minimalist product design",
                "a colorful marketing material",
                "a professional brand poster",
                "a simple product packaging",
                "a modern tech gadget",
                "a charging device",
                "a smart home device",
                "an audio product",
                "a sleek electronic product",
                "a vibrant promotional design"
            ]

            inputs = self.processor(
                text=descriptions,
                images=image,
                return_tensors="pt",
                padding=True
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            with torch.no_grad():
                outputs = self.model(**inputs)
                probs = outputs.logits_per_image.softmax(dim=1)[0]

            # 找到最匹配的描述
            best_idx = probs.argmax().item()
            best_prob = probs[best_idx].item()
            best_desc = descriptions[best_idx]

            logger.info(f"CLIP 图像识别: {best_desc} (置信度: {best_prob:.3f})")

            return best_desc

        except Exception as e:
            logger.error(f"图像描述生成失败: {e}")
            return "unknown content"

    def detect_semantic_similarity(
        self,
        image: Image.Image,
        brand_keywords: List[str],
        negative_keywords: Optional[List[str]] = None
    ) -> Dict:
        """
        检测图像与品牌关键词的语义相似度

        Args:
            image: PIL Image 对象
            brand_keywords: 品牌关键词列表（如 ["科技", "创新", "专业"]）
            negative_keywords: 负面关键词列表（应避免的风格）

        Returns:
            {
                'overall_score': float,  # 总体语义相似度分数 0-100
                'keyword_scores': Dict[str, float],  # 每个关键词的匹配度
                'negative_scores': Dict[str, float],  # 负面关键词的匹配度（越低越好）
                'brand_alignment': str  # 品牌一致性描述
            }
        """
        self._load_model()

        try:
            # 1. 先识别图像内容
            image_description = self.describe_image(image)
            logger.info(f"图像内容: {image_description}")

            # 2. 构建品牌描述文本和对比文本
            brand_text = self._build_brand_text(brand_keywords)

            # 构建对比文本列表：品牌描述 vs 通用描述 vs 负面描述
            contrast_texts = [
                brand_text,  # 品牌特征描述
                "a generic commercial product photo",  # 通用产品
                "an unprofessional low-quality design"  # 低质量设计
            ]

            # 3. 编码图像和多个对比文本
            inputs = self.processor(
                text=contrast_texts,
                images=image,
                return_tensors="pt",
                padding=True
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            # 4. 计算相似度 - 在多个选项中选择最匹配的
            with torch.no_grad():
                outputs = self.model(**inputs)
                # softmax 在3个选项中选择，品牌描述是第一个选项
                probs = outputs.logits_per_image.softmax(dim=1)[0]
                brand_prob = probs[0].item()  # 品牌描述的概率
                generic_prob = probs[1].item()  # 通用描述的概率
                low_quality_prob = probs[2].item()  # 低质量的概率

                # 使用品牌概率作为相似度
                similarity = brand_prob

                logger.info(f"CLIP 三选一结果: 品牌={brand_prob:.4f}, 通用={generic_prob:.4f}, 低质量={low_quality_prob:.4f}")

            # 5. 计算每个关键词的单独得分
            keyword_scores = self._calculate_keyword_scores(image, brand_keywords)

            # 5. 检测负面关键词（如果有）
            negative_scores = {}
            if negative_keywords:
                negative_scores = self._calculate_keyword_scores(image, negative_keywords)

            # 6. 计算总体分数（0-100）- 使用真实的 CLIP 相似度
            # 将 CLIP 的相似度（0-1）转换为分数（0-100）
            # CLIP 的 softmax 输出已经是概率，直接乘以 100
            base_score = similarity * 100

            logger.info(f"CLIP 原始相似度: {similarity:.4f}, 基础分数: {base_score:.1f}")

            # 结合关键词匹配度进行微调（而不是简单相乘）
            if keyword_scores:
                avg_keyword = np.mean(list(keyword_scores.values()))
                # 关键词匹配作为辅助，权重较小（20%）
                adjusted_score = base_score * 0.8 + avg_keyword * 100 * 0.2
                logger.info(f"关键词平均匹配度: {avg_keyword:.4f}, 调整后分数: {adjusted_score:.1f}")
            else:
                adjusted_score = base_score

            # 如果有负面关键词匹配度高，则降低分数
            if negative_scores:
                avg_negative = np.mean(list(negative_scores.values()))
                logger.info(f"负面关键词匹配度: {avg_negative:.4f}")
                adjusted_score = adjusted_score * (1 - avg_negative * 0.3)  # 最多减少30%

            overall_score = min(100, max(0, adjusted_score))
            logger.info(f"最终语义分数: {overall_score:.1f}")

            # 7. 生成品牌一致性描述
            brand_alignment = self._generate_alignment_description(overall_score, keyword_scores)

            return {
                'overall_score': overall_score,
                'keyword_scores': keyword_scores,
                'negative_scores': negative_scores,
                'brand_alignment': brand_alignment,
                'similarity_raw': similarity,
                'image_description': image_description,  # 添加图像描述
                'suggestions': self._generate_semantic_suggestions(
                    image_description, keyword_scores, overall_score, brand_keywords
                )
            }

        except Exception as e:
            logger.error(f"语义检测失败: {e}")
            return {
                'overall_score': 0,
                'keyword_scores': {},
                'negative_scores': {},
                'brand_alignment': '检测失败',
                'error': str(e)
            }

    def detect_style_consistency(
        self,
        image: Image.Image,
        reference_image: Optional[Image.Image] = None,
        style_keywords: Optional[List[str]] = None
    ) -> Dict:
        """
        检测图像风格一致性

        Args:
            image: 待检测图像
            reference_image: 参考图像（品牌指南示例图）
            style_keywords: 风格关键词（如 ["简约", "现代", "渐变"]）

        Returns:
            {
                'style_score': float,  # 风格一致性分数 0-100
                'style_keywords_match': Dict[str, float],  # 风格关键词匹配度
                'visual_similarity': float,  # 与参考图的视觉相似度
                'style_description': str  # 风格描述
            }
        """
        self._load_model()

        try:
            style_score = 0
            style_keywords_match = {}
            visual_similarity = 0

            # 1. 如果有参考图像，计算视觉相似度
            if reference_image:
                visual_similarity = self._calculate_image_similarity(image, reference_image)
                logger.info(f"与参考图像的视觉相似度: {visual_similarity:.4f}")
                style_score += visual_similarity * 50  # 占50%权重

            # 2. 如果有风格关键词，计算匹配度
            if style_keywords:
                style_keywords_match = self._calculate_keyword_scores(image, style_keywords)
                avg_keyword_match = np.mean(list(style_keywords_match.values()))
                logger.info(f"风格关键词平均匹配度: {avg_keyword_match:.4f}")
                style_score += avg_keyword_match * 100 * 0.5  # 占50%权重

            # 如果两者都没有，无法进行风格检测
            if not reference_image and not style_keywords:
                logger.warning("未提供参考图像或风格关键词，无法进行风格检测")
                return {
                    'style_score': 0,
                    'style_keywords_match': {},
                    'visual_similarity': 0,
                    'style_description': '未配置风格检测参数',
                    'has_data': False
                }

            logger.info(f"最终风格分数: {style_score:.1f}")

            # 3. 生成风格描述
            style_description = self._generate_style_description(
                style_score, style_keywords_match, visual_similarity
            )

            return {
                'style_score': min(100, max(0, style_score)),
                'style_keywords_match': style_keywords_match,
                'visual_similarity': visual_similarity,
                'style_description': style_description
            }

        except Exception as e:
            logger.error(f"风格检测失败: {e}")
            return {
                'style_score': 0,
                'style_keywords_match': {},
                'visual_similarity': 0,
                'style_description': '检测失败',
                'error': str(e)
            }

    def _build_brand_text(self, keywords: List[str]) -> str:
        """构建品牌描述文本"""
        # 将关键词组合成自然语言描述
        if len(keywords) == 0:
            return "brand visual design"
        elif len(keywords) == 1:
            return f"a {keywords[0]} brand design"
        else:
            return f"a {', '.join(keywords[:-1])} and {keywords[-1]} brand design"

    def _calculate_keyword_scores(
        self,
        image: Image.Image,
        keywords: List[str]
    ) -> Dict[str, float]:
        """计算每个关键词与图像的匹配度 - 使用真实的余弦相似度"""
        if not keywords:
            return {}

        keyword_scores = {}

        for keyword in keywords:
            # 构建正面和负面描述对比
            # 正面：该关键词
            # 负面：通用描述（用于归一化）
            texts = [
                f"a {keyword} brand design",
                "a generic product photo"
            ]

            inputs = self.processor(
                text=texts,
                images=image,
                return_tensors="pt",
                padding=True
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            with torch.no_grad():
                outputs = self.model(**inputs)
                # 使用 softmax 在正面/负面之间选择
                # logits_per_image[0][0] 是正面描述的得分
                probs = outputs.logits_per_image.softmax(dim=1)[0]
                keyword_score = probs[0].item()  # 正面描述的概率

            keyword_scores[keyword] = keyword_score
            logger.info(f"  - 关键词 '{keyword}' 匹配度: {keyword_score:.4f}")

        return keyword_scores

    def _calculate_image_similarity(
        self,
        image1: Image.Image,
        image2: Image.Image
    ) -> float:
        """计算两张图像的视觉相似度"""
        # 使用 CLIP 的图像编码器
        inputs1 = self.processor(images=image1, return_tensors="pt")
        inputs2 = self.processor(images=image2, return_tensors="pt")

        inputs1 = {k: v.to(self.device) for k, v in inputs1.items()}
        inputs2 = {k: v.to(self.device) for k, v in inputs2.items()}

        with torch.no_grad():
            features1 = self.model.get_image_features(**inputs1)
            features2 = self.model.get_image_features(**inputs2)

            # 计算余弦相似度
            features1 = features1 / features1.norm(dim=-1, keepdim=True)
            features2 = features2 / features2.norm(dim=-1, keepdim=True)
            similarity = (features1 @ features2.T).item()

        return similarity

    def _generate_alignment_description(
        self,
        score: float,
        keyword_scores: Dict[str, float]
    ) -> str:
        """生成品牌一致性描述"""
        if score >= 85:
            return "完美体现品牌特质，视觉传达准确"
        elif score >= 70:
            return "较好地传达品牌感觉，部分关键词匹配良好"
        elif score >= 55:
            return "基本符合品牌调性，但品牌感不够强烈"
        else:
            return "品牌感觉偏离较大，建议重新设计"

    def _generate_style_description(
        self,
        score: float,
        keyword_scores: Dict[str, float],
        visual_similarity: float
    ) -> str:
        """生成风格描述"""
        if score >= 85:
            return "视觉风格高度一致，完全符合品牌规范"
        elif score >= 70:
            return "风格基本一致，整体协调"
        elif score >= 55:
            return "风格有一定相似性，但存在偏差"
        else:
            return "风格差异明显，需要调整"

    def _generate_semantic_suggestions(
        self,
        image_description: str,
        keyword_scores: Dict[str, float],
        overall_score: float,
        brand_keywords: List[str]
    ) -> List[str]:
        """生成语义优化建议"""
        suggestions = []

        # 1. 基于图像内容的建议
        suggestions.append(f"**图像内容识别**: {image_description}")

        # 2. 基于整体分数的建议
        if overall_score < 60:
            suggestions.append("图像内容与品牌调性偏离较大，建议重新设计，突出品牌特质")
        elif overall_score < 75:
            suggestions.append("图像基本符合品牌调性，但品牌感不够强烈，建议加强品牌元素")

        # 3. 基于关键词匹配的具体建议
        if keyword_scores:
            low_score_keywords = [k for k, v in keyword_scores.items() if v < 0.3]
            if low_score_keywords:
                suggestions.append(
                    f"缺少以下品牌特质的体现: {', '.join(low_score_keywords)}。"
                    f"建议在设计中融入这些元素"
                )

            high_score_keywords = [k for k, v in keyword_scores.items() if v > 0.4]
            if high_score_keywords:
                suggestions.append(
                    f"已较好体现: {', '.join(high_score_keywords)}。继续保持这些特征"
                )

        # 4. 具体的设计建议
        if "colorful" in image_description or "vibrant" in image_description:
            if any(k in brand_keywords for k in ["简洁", "专业", "科技"]):
                suggestions.append("当前设计较为多彩，建议简化配色，突出品牌主色，增强专业感")

        if "minimalist" in image_description or "simple" in image_description:
            suggestions.append("设计风格简洁，符合现代品牌趋势，建议继续保持")

        return suggestions


def create_semantic_detector(device: Optional[str] = None) -> SemanticDetector:
    """
    创建语义检测器的工厂函数

    Args:
        device: 设备选择

    Returns:
        SemanticDetector 实例
    """
    return SemanticDetector(device=device)
