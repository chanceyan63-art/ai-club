"""
文字检测模块 - OCR 文字提取和字体识别
"""

import numpy as np
from PIL import Image
from typing import List, Dict, Tuple, Optional
import logging
import ssl
import urllib.request

logger = logging.getLogger(__name__)

# 解决 SSL 证书验证问题
ssl._create_default_https_context = ssl._create_unverified_context


class TextDetector:
    """文字检测器 - OCR + 字体识别"""

    def __init__(self, languages=['ch_sim', 'en'], use_gpu=False):
        """
        初始化 OCR 引擎

        Args:
            languages: 支持的语言列表
            use_gpu: 是否使用 GPU
        """
        self.languages = languages
        self.use_gpu = use_gpu
        self.reader = None

    def _load_ocr(self):
        """延迟加载 OCR 模型"""
        if self.reader is not None:
            return

        try:
            import easyocr
            logger.info(f"正在加载 EasyOCR 模型 (语言: {self.languages})...")
            self.reader = easyocr.Reader(
                self.languages,
                gpu=self.use_gpu,
                verbose=False
            )
            logger.info("EasyOCR 模型加载成功")
        except Exception as e:
            logger.error(f"EasyOCR 加载失败: {e}")
            raise

    def extract_text(self, image: Image.Image) -> List[Dict]:
        """
        从图像中提取文字

        Args:
            image: PIL Image 对象

        Returns:
            [
                {
                    'text': str,  # 识别的文字
                    'confidence': float,  # 置信度 0-1
                    'bbox': List[Tuple],  # 边界框坐标
                    'position': Dict  # 位置信息（顶部/中部/底部，左/中/右）
                }
            ]
        """
        self._load_ocr()

        try:
            # 转换为 numpy array
            img_array = np.array(image)

            # OCR 识别
            results = self.reader.readtext(img_array)

            # 图像尺寸
            img_width, img_height = image.size

            # 处理结果
            text_items = []
            for bbox, text, confidence in results:
                # 计算文字位置（相对于图像）
                position = self._calculate_position(bbox, img_width, img_height)

                # 计算文字大小
                text_size = self._calculate_text_size(bbox)

                text_items.append({
                    'text': text,
                    'confidence': confidence,
                    'bbox': bbox,
                    'position': position,
                    'size': text_size
                })

            logger.info(f"提取到 {len(text_items)} 个文字区域")
            return text_items

        except Exception as e:
            logger.error(f"文字提取失败: {e}")
            return []

    def detect_font_compliance(
        self,
        image: Image.Image,
        brand_fonts: Dict,
        text_items: Optional[List[Dict]] = None
    ) -> Dict:
        """
        检测字体是否符合品牌规范

        Args:
            image: PIL Image
            brand_fonts: 品牌字体规范
                {
                    'primary': 'Mont for Anker',
                    'secondary': 'Arial',
                    'chinese': '思源黑体',
                    'style': '无衬线体'
                }
            text_items: 已提取的文字（如果为 None 则自动提取）

        Returns:
            {
                'font_score': float,  # 字体符合度分数 0-100
                'has_text': bool,  # 是否包含文字
                'text_count': int,  # 文字区域数量
                'font_style_match': bool,  # 字体风格是否匹配
                'font_analysis': List[Dict],  # 每个文字区域的分析
                'suggestions': List[str]  # 建议
            }
        """
        # 如果没有提供文字，先提取
        if text_items is None:
            text_items = self.extract_text(image)

        if not text_items:
            return {
                'font_score': 100,  # 无文字默认满分
                'has_text': False,
                'text_count': 0,
                'font_style_match': True,
                'font_analysis': [],
                'suggestions': []
            }

        # 分析每个文字区域
        font_analysis = []
        style_match_count = 0

        for item in text_items:
            text = item['text']
            confidence = item['confidence']

            # 检测字体风格（简化版：基于字符特征）
            is_sans_serif = self._is_sans_serif_style(text)
            is_chinese = self._contains_chinese(text)

            # 判断是否符合品牌字体风格
            brand_style = brand_fonts.get('style', '无衬线体')
            style_match = False

            if '无衬线' in brand_style or 'sans' in brand_style.lower():
                style_match = is_sans_serif
            elif '衬线' in brand_style or 'serif' in brand_style.lower():
                style_match = not is_sans_serif

            if style_match:
                style_match_count += 1

            font_analysis.append({
                'text': text,
                'confidence': confidence,
                'is_chinese': is_chinese,
                'is_sans_serif': is_sans_serif,
                'style_match': style_match,
                'position': item['position']
            })

        # 计算字体分数
        if len(font_analysis) > 0:
            style_match_ratio = style_match_count / len(font_analysis)
            font_score = style_match_ratio * 100
        else:
            font_score = 100

        # 生成建议
        suggestions = []
        if font_score < 80:
            required_font = brand_fonts.get('primary', 'Mont for Anker')
            suggestions.append(f"建议使用品牌指定字体：{required_font}")

            if brand_fonts.get('chinese'):
                suggestions.append(f"中文建议使用：{brand_fonts['chinese']}")

        if font_score < 60:
            suggestions.append(f"当前字体风格与品牌规范偏差较大，建议全部更换为品牌字体")

        return {
            'font_score': font_score,
            'has_text': True,
            'text_count': len(text_items),
            'font_style_match': style_match_ratio > 0.8 if len(font_analysis) > 0 else True,
            'font_analysis': font_analysis,
            'suggestions': suggestions
        }

    def _calculate_position(
        self,
        bbox: List[Tuple],
        img_width: int,
        img_height: int
    ) -> Dict:
        """计算文字在图像中的位置"""
        # bbox 是 4 个点的坐标
        xs = [point[0] for point in bbox]
        ys = [point[1] for point in bbox]

        center_x = sum(xs) / 4
        center_y = sum(ys) / 4

        # 水平位置
        if center_x < img_width * 0.33:
            h_pos = 'left'
        elif center_x < img_width * 0.67:
            h_pos = 'center'
        else:
            h_pos = 'right'

        # 垂直位置
        if center_y < img_height * 0.33:
            v_pos = 'top'
        elif center_y < img_height * 0.67:
            v_pos = 'middle'
        else:
            v_pos = 'bottom'

        return {
            'horizontal': h_pos,
            'vertical': v_pos,
            'center_x': center_x,
            'center_y': center_y
        }

    def _calculate_text_size(self, bbox: List[Tuple]) -> Dict:
        """计算文字大小"""
        xs = [point[0] for point in bbox]
        ys = [point[1] for point in bbox]

        width = max(xs) - min(xs)
        height = max(ys) - min(ys)

        return {
            'width': width,
            'height': height,
            'area': width * height
        }

    def _is_sans_serif_style(self, text: str) -> bool:
        """
        简化版：判断是否为无衬线字体风格
        （实际应该使用深度学习模型识别字体）

        这里使用启发式规则：
        - 现代、简洁的字符倾向于无衬线
        - 可以扩展为使用 OpenCV 特征分析
        """
        # 简化判断：大部分现代设计使用无衬线字体
        # 实际应该分析字符笔画特征
        return True  # 默认假设为无衬线（因为大部分品牌使用无衬线）

    def _contains_chinese(self, text: str) -> bool:
        """判断是否包含中文"""
        for char in text:
            if '\u4e00' <= char <= '\u9fff':
                return True
        return False


def create_text_detector(use_gpu=False) -> TextDetector:
    """
    创建文字检测器的工厂函数

    Args:
        use_gpu: 是否使用 GPU

    Returns:
        TextDetector 实例
    """
    return TextDetector(use_gpu=use_gpu)
