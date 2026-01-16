"""
颜色提取器模块
从图像中提取主要颜色
"""

import numpy as np
from typing import List, Dict
from src.utils.image_utils import load_image, extract_dominant_colors, resize_image
from src.utils.color_utils import color_to_dict, normalize_colors


class ColorExtractor:
    """颜色提取器"""

    def __init__(self, num_colors: int = 5, min_ratio: float = 0.05):
        """
        初始化颜色提取器

        Args:
            num_colors: 提取的颜色数量
            min_ratio: 最小占比阈值
        """
        self.num_colors = num_colors
        self.min_ratio = min_ratio

    def extract_from_image(self, image_path_or_bytes, resize_max: int = 800) -> List[Dict]:
        """
        从图像中提取主要颜色

        Args:
            image_path_or_bytes: 图像路径或字节数据
            resize_max: 调整图像大小以加快处理速度

        Returns:
            颜色列表，每个元素为 {rgb, hex, lab, ratio, name}
        """
        # 加载图像
        image = load_image(image_path_or_bytes)

        # 调整大小以加快处理
        image = resize_image(image, max_width=resize_max, max_height=resize_max)

        # 提取主色调
        colors_raw = extract_dominant_colors(image, self.num_colors, self.min_ratio)

        # 转换为字典格式
        colors = []
        for rgb, ratio in colors_raw:
            color_dict = color_to_dict(rgb, ratio)
            colors.append(color_dict)

        # 归一化占比
        colors = normalize_colors(colors)

        return colors

    def extract_from_multiple_images(self, image_paths: List[str]) -> List[Dict]:
        """
        从多张图像中提取颜色并合并

        Args:
            image_paths: 图像路径列表

        Returns:
            合并后的颜色列表
        """
        all_colors = []

        for path in image_paths:
            colors = self.extract_from_image(path)
            all_colors.extend(colors)

        # 合并相似颜色
        merged_colors = self._merge_similar_colors(all_colors)

        # 重新归一化
        merged_colors = normalize_colors(merged_colors)

        # 按占比排序
        merged_colors.sort(key=lambda x: x['ratio'], reverse=True)

        return merged_colors[:self.num_colors]

    def _merge_similar_colors(self, colors: List[Dict], threshold: float = 15.0) -> List[Dict]:
        """
        合并相似的颜色

        Args:
            colors: 颜色列表
            threshold: ΔE 阈值，小于此值的颜色会被合并

        Returns:
            合并后的颜色列表
        """
        from src.utils.color_utils import calculate_delta_e

        if not colors:
            return []

        merged = []
        used = [False] * len(colors)

        for i, color1 in enumerate(colors):
            if used[i]:
                continue

            # 合并组
            group = [color1]
            used[i] = True

            for j, color2 in enumerate(colors):
                if i != j and not used[j]:
                    rgb1 = tuple(color1['rgb'])
                    rgb2 = tuple(color2['rgb'])

                    delta_e = calculate_delta_e(rgb1, rgb2)

                    if delta_e < threshold:
                        group.append(color2)
                        used[j] = True

            # 计算平均颜色和总占比
            avg_rgb = [
                int(np.mean([c['rgb'][0] for c in group])),
                int(np.mean([c['rgb'][1] for c in group])),
                int(np.mean([c['rgb'][2] for c in group]))
            ]

            total_ratio = sum(c['ratio'] for c in group)

            merged_color = color_to_dict(tuple(avg_rgb), total_ratio)
            merged.append(merged_color)

        return merged

    def suggest_color_names(self, colors: List[Dict]) -> List[Dict]:
        """
        为颜色建议名称

        Args:
            colors: 颜色列表

        Returns:
            添加了建议名称的颜色列表
        """
        # 按占比排序
        sorted_colors = sorted(colors, key=lambda x: x['ratio'], reverse=True)

        # 命名规则
        prefixes = ["主", "辅助", "点缀", "背景", "强调"]

        for i, color in enumerate(sorted_colors):
            base_name = color.get('name', '颜色')

            if i < len(prefixes):
                suggested_name = f"{prefixes[i]}{base_name}"
            else:
                suggested_name = f"{base_name}{i+1}"

            color['suggested_name'] = suggested_name

        return sorted_colors

    def visualize_palette(self, colors: List[Dict], width: int = 600, height: int = 100):
        """
        可视化颜色色板

        Args:
            colors: 颜色列表
            width: 宽度
            height: 高度

        Returns:
            色板图像（numpy 数组）
        """
        from src.utils.image_utils import create_color_palette_image

        rgb_colors = [tuple(c['rgb']) for c in colors]
        return create_color_palette_image(rgb_colors, width, height)
