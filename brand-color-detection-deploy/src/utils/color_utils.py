"""
颜色工具函数模块
提供颜色空间转换、ΔE 计算、颜色分析等功能
"""

import numpy as np
from typing import Tuple, List, Dict
from colormath.color_objects import sRGBColor, LabColor
from colormath.color_conversions import convert_color
from colormath.color_diff import delta_e_cie2000


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """
    将 HEX 颜色转换为 RGB

    Args:
        hex_color: HEX 颜色字符串，如 "#FF0000" 或 "FF0000"

    Returns:
        RGB 元组 (r, g, b)，值范围 0-255
    """
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    """
    将 RGB 颜色转换为 HEX

    Args:
        rgb: RGB 元组 (r, g, b)，值范围 0-255

    Returns:
        HEX 颜色字符串，如 "#FF0000"
    """
    return '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2])


def rgb_to_lab(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    """
    将 RGB 颜色转换为 Lab 色彩空间

    Args:
        rgb: RGB 元组 (r, g, b)，值范围 0-255

    Returns:
        Lab 元组 (L, a, b)
    """
    # 归一化 RGB 到 0-1
    rgb_normalized = tuple(c / 255.0 for c in rgb)

    # 转换为 sRGB 对象
    rgb_color = sRGBColor(rgb_normalized[0], rgb_normalized[1], rgb_normalized[2])

    # 转换为 Lab
    lab_color = convert_color(rgb_color, LabColor)

    return (lab_color.lab_l, lab_color.lab_a, lab_color.lab_b)


def lab_to_rgb(lab: Tuple[float, float, float]) -> Tuple[int, int, int]:
    """
    将 Lab 颜色转换为 RGB

    Args:
        lab: Lab 元组 (L, a, b)

    Returns:
        RGB 元组 (r, g, b)，值范围 0-255
    """
    lab_color = LabColor(lab[0], lab[1], lab[2])
    rgb_color = convert_color(lab_color, sRGBColor)

    # 转换为 0-255 范围并钳制
    rgb = tuple(int(np.clip(c * 255, 0, 255)) for c in rgb_color.get_value_tuple())

    return rgb


def calculate_delta_e(color1_rgb: Tuple[int, int, int],
                     color2_rgb: Tuple[int, int, int]) -> float:
    """
    计算两个颜色之间的 ΔE (CIE2000) 差异

    ΔE 值含义：
    - < 1.0: 人眼几乎无法察觉
    - 1.0-3.0: 专业人士可察觉
    - 3.0-5.0: 一般人可察觉
    - 5.0-10.0: 明显差异
    - > 10.0: 完全不同的颜色

    Args:
        color1_rgb: 第一个颜色的 RGB 元组
        color2_rgb: 第二个颜色的 RGB 元组

    Returns:
        ΔE 值（浮点数）
    """
    # 转换为 Lab 空间
    lab1 = rgb_to_lab(color1_rgb)
    lab2 = rgb_to_lab(color2_rgb)

    # 创建 Lab 颜色对象
    color1_lab = LabColor(lab1[0], lab1[1], lab1[2])
    color2_lab = LabColor(lab2[0], lab2[1], lab2[2])

    # 计算 ΔE2000
    delta_e = delta_e_cie2000(color1_lab, color2_lab)

    return float(delta_e)


def find_closest_brand_color(material_color_rgb: Tuple[int, int, int],
                             brand_colors: List[Dict]) -> Dict:
    """
    找到与物料颜色最接近的品牌色

    Args:
        material_color_rgb: 物料颜色的 RGB 元组
        brand_colors: 品牌颜色列表，每个元素包含 {"rgb": [...], "name": "..."}

    Returns:
        最接近的品牌色信息，包含 ΔE 值
    """
    min_delta_e = float('inf')
    closest_color = None

    for brand_color in brand_colors:
        brand_rgb = tuple(brand_color['rgb'])
        delta_e = calculate_delta_e(material_color_rgb, brand_rgb)

        if delta_e < min_delta_e:
            min_delta_e = delta_e
            closest_color = {
                'brand_color': brand_color,
                'delta_e': delta_e
            }

    return closest_color


def evaluate_color_match(delta_e: float) -> Dict[str, any]:
    """
    根据 ΔE 值评估颜色匹配程度

    Args:
        delta_e: ΔE 值

    Returns:
        评估结果字典，包含分数和等级
    """
    if delta_e < 1.0:
        score = 100
        level = "完美匹配"
        description = "颜色几乎完全一致"
    elif delta_e < 3.0:
        score = 95
        level = "极好"
        description = "极小差异，仅专业人士可察觉"
    elif delta_e < 5.0:
        score = 85
        level = "优秀"
        description = "轻微差异，一般人可察觉"
    elif delta_e < 10.0:
        score = 70
        level = "良好"
        description = "明显差异，但仍可接受"
    elif delta_e < 20.0:
        score = 50
        level = "一般"
        description = "差异明显，需要调整"
    else:
        score = 30
        level = "不合格"
        description = "完全不同的颜色"

    return {
        'score': score,
        'level': level,
        'description': description,
        'delta_e': delta_e
    }


def rgb_to_hsv(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    """
    将 RGB 转换为 HSV 色彩空间

    Args:
        rgb: RGB 元组 (r, g, b)，值范围 0-255

    Returns:
        HSV 元组 (h, s, v)，h: 0-360, s: 0-1, v: 0-1
    """
    r, g, b = [x / 255.0 for x in rgb]

    max_c = max(r, g, b)
    min_c = min(r, g, b)
    diff = max_c - min_c

    # 计算 H (色相)
    if diff == 0:
        h = 0
    elif max_c == r:
        h = 60 * (((g - b) / diff) % 6)
    elif max_c == g:
        h = 60 * (((b - r) / diff) + 2)
    else:
        h = 60 * (((r - g) / diff) + 4)

    # 计算 S (饱和度)
    s = 0 if max_c == 0 else diff / max_c

    # 计算 V (明度)
    v = max_c

    return (h, s, v)


def get_color_name(rgb: Tuple[int, int, int]) -> str:
    """
    根据 RGB 值获取颜色的中文名称（简化版）

    Args:
        rgb: RGB 元组 (r, g, b)

    Returns:
        颜色名称字符串
    """
    r, g, b = rgb
    h, s, v = rgb_to_hsv(rgb)

    # 判断黑白灰
    if s < 0.1:
        if v < 0.2:
            return "黑色"
        elif v > 0.8:
            return "白色"
        else:
            return "灰色"

    # 根据色相判断颜色
    if h < 15 or h >= 345:
        return "红色"
    elif h < 45:
        return "橙色"
    elif h < 75:
        return "黄色"
    elif h < 165:
        return "绿色"
    elif h < 255:
        return "蓝色"
    elif h < 285:
        return "紫色"
    elif h < 315:
        return "品红色"
    else:
        return "粉红色"


def color_to_dict(rgb: Tuple[int, int, int],
                 ratio: float = 0.0,
                 name: str = None) -> Dict:
    """
    将颜色信息转换为字典格式

    Args:
        rgb: RGB 元组
        ratio: 颜色占比（0-1）
        name: 颜色名称（可选）

    Returns:
        颜色信息字典
    """
    lab = rgb_to_lab(rgb)
    hex_color = rgb_to_hex(rgb)

    if name is None:
        name = get_color_name(rgb)

    return {
        'rgb': list(rgb),
        'hex': hex_color,
        'lab': list(lab),
        'ratio': ratio,
        'name': name
    }


def normalize_colors(colors: List[Dict]) -> List[Dict]:
    """
    归一化颜色列表，确保占比总和为 1.0

    Args:
        colors: 颜色列表

    Returns:
        归一化后的颜色列表
    """
    total_ratio = sum(c.get('ratio', 0) for c in colors)

    if total_ratio == 0:
        # 如果没有占比信息，平均分配
        ratio_each = 1.0 / len(colors) if colors else 0
        for color in colors:
            color['ratio'] = ratio_each
    else:
        # 归一化
        for color in colors:
            color['ratio'] = color.get('ratio', 0) / total_ratio

    return colors
