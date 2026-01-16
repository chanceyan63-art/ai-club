"""
图像解析器模块
处理品牌指南图像文件
"""

from typing import List, Dict, Union
from src.utils.image_utils import load_image
from src.brand_parser.color_extractor import ColorExtractor


class ImageParser:
    """图像解析器"""

    def __init__(self):
        self.color_extractor = ColorExtractor(num_colors=6, min_ratio=0.03)

    def parse(self, image_path_or_bytes: Union[str, bytes]) -> Dict:
        """
        解析品牌指南图像

        Args:
            image_path_or_bytes: 图像路径或字节数据

        Returns:
            解析结果字典
        """
        # 加载图像
        image = load_image(image_path_or_bytes)

        # 提取颜色
        colors = self.color_extractor.extract_from_image(image_path_or_bytes)

        # 建议颜色名称
        colors = self.color_extractor.suggest_color_names(colors)

        # 分析图像布局
        from src.utils.image_utils import detect_image_layout
        layout = detect_image_layout(image)

        return {
            'colors': colors,
            'layout': layout,
            'source_type': 'image'
        }

    def parse_multiple(self, image_paths: List[str]) -> Dict:
        """
        解析多张品牌指南图像

        Args:
            image_paths: 图像路径列表

        Returns:
            解析结果字典
        """
        # 从多张图像提取颜色
        colors = self.color_extractor.extract_from_multiple_images(image_paths)

        # 建议颜色名称
        colors = self.color_extractor.suggest_color_names(colors)

        return {
            'colors': colors,
            'source_type': 'multiple_images',
            'image_count': len(image_paths)
        }
