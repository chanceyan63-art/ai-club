"""
图像处理工具函数模块
提供图像加载、预处理、颜色提取等功能
"""

import numpy as np
from PIL import Image
import cv2
from typing import Tuple, List, Union
import io


def load_image(image_path_or_bytes: Union[str, bytes]) -> np.ndarray:
    """
    加载图像文件

    Args:
        image_path_or_bytes: 图像文件路径或字节数据

    Returns:
        numpy 数组，RGB 格式
    """
    if isinstance(image_path_or_bytes, bytes):
        # 从字节加载
        image = Image.open(io.BytesIO(image_path_or_bytes))
    else:
        # 从文件路径加载
        image = Image.open(image_path_or_bytes)

    # 转换为 RGB（如果是 RGBA 或其他格式）
    if image.mode != 'RGB':
        image = image.convert('RGB')

    # 转换为 numpy 数组
    return np.array(image)


def resize_image(image: np.ndarray,
                max_width: int = 1920,
                max_height: int = 1080) -> np.ndarray:
    """
    调整图像大小（保持宽高比）

    Args:
        image: 图像数组
        max_width: 最大宽度
        max_height: 最大高度

    Returns:
        调整后的图像数组
    """
    height, width = image.shape[:2]

    # 计算缩放比例
    scale = min(max_width / width, max_height / height, 1.0)

    if scale < 1.0:
        new_width = int(width * scale)
        new_height = int(height * scale)
        image = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)

    return image


def extract_dominant_colors(image: np.ndarray,
                           num_colors: int = 5,
                           min_ratio: float = 0.05) -> List[Tuple]:
    """
    使用 K-means 聚类提取图像的主色调

    Args:
        image: 图像数组 (RGB)
        num_colors: 提取的颜色数量
        min_ratio: 最小占比阈值，低于此值的颜色会被过滤

    Returns:
        颜色列表，每个元素为 (rgb, ratio)
    """
    # 将图像重塑为像素列表
    pixels = image.reshape(-1, 3).astype(np.float32)

    # 使用 K-means 聚类
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
    _, labels, centers = cv2.kmeans(pixels, num_colors, None, criteria, 10,
                                    cv2.KMEANS_PP_CENTERS)

    # 计算每个簇的大小（颜色占比）
    unique, counts = np.unique(labels, return_counts=True)
    total_pixels = len(labels)

    # 创建颜色和占比列表
    colors = []
    for idx, count in zip(unique, counts):
        ratio = count / total_pixels

        # 过滤占比过小的颜色
        if ratio >= min_ratio:
            rgb = tuple(int(c) for c in centers[idx])
            colors.append((rgb, ratio))

    # 按占比排序（从高到低）
    colors.sort(key=lambda x: x[1], reverse=True)

    return colors


def calculate_color_distribution(image: np.ndarray,
                                 target_colors: List[Tuple[int, int, int]],
                                 tolerance: float = 30.0) -> List[float]:
    """
    计算指定颜色在图像中的分布比例

    Args:
        image: 图像数组 (RGB)
        target_colors: 目标颜色列表 [(r, g, b), ...]
        tolerance: 颜色容差（欧氏距离）

    Returns:
        每个目标颜色的占比列表
    """
    pixels = image.reshape(-1, 3)
    total_pixels = len(pixels)

    ratios = []
    for target_color in target_colors:
        target = np.array(target_color)

        # 计算欧氏距离
        distances = np.linalg.norm(pixels - target, axis=1)

        # 统计在容差范围内的像素数
        match_count = np.sum(distances <= tolerance)
        ratio = match_count / total_pixels

        ratios.append(ratio)

    return ratios


def remove_background(image: np.ndarray,
                     bg_color: Tuple[int, int, int] = (255, 255, 255),
                     tolerance: int = 30) -> np.ndarray:
    """
    移除图像背景（简化版）

    Args:
        image: 图像数组 (RGB)
        bg_color: 背景颜色
        tolerance: 颜色容差

    Returns:
        移除背景后的图像（背景变为透明）
    """
    # 转换为 RGBA
    if image.shape[2] == 3:
        alpha = np.ones((image.shape[0], image.shape[1], 1), dtype=np.uint8) * 255
        image_rgba = np.concatenate([image, alpha], axis=2)
    else:
        image_rgba = image.copy()

    # 计算与背景色的距离
    bg_array = np.array(bg_color)
    distances = np.linalg.norm(image[:, :, :3] - bg_array, axis=2)

    # 将接近背景色的像素设为透明
    image_rgba[distances <= tolerance, 3] = 0

    return image_rgba


def crop_to_content(image: np.ndarray,
                   padding: int = 10) -> np.ndarray:
    """
    裁剪图像到内容区域（去除空白边缘）

    Args:
        image: 图像数组
        padding: 保留的边距像素

    Returns:
        裁剪后的图像
    """
    # 转换为灰度图
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    else:
        gray = image

    # 二值化
    _, binary = cv2.threshold(gray, 250, 255, cv2.THRESH_BINARY_INV)

    # 查找轮廓
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        # 获取所有轮廓的边界框
        x, y, w, h = cv2.boundingRect(np.concatenate(contours))

        # 添加 padding
        x = max(0, x - padding)
        y = max(0, y - padding)
        w = min(image.shape[1] - x, w + 2 * padding)
        h = min(image.shape[0] - y, h + 2 * padding)

        # 裁剪
        return image[y:y+h, x:x+w]

    return image


def calculate_image_brightness(image: np.ndarray) -> float:
    """
    计算图像的平均亮度

    Args:
        image: 图像数组 (RGB)

    Returns:
        亮度值 (0-255)
    """
    # 转换为灰度图
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

    # 计算平均亮度
    return float(np.mean(gray))


def calculate_image_contrast(image: np.ndarray) -> float:
    """
    计算图像的对比度

    Args:
        image: 图像数组 (RGB)

    Returns:
        对比度值（标准差）
    """
    # 转换为灰度图
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

    # 计算标准差作为对比度指标
    return float(np.std(gray))


def detect_image_layout(image: np.ndarray) -> dict:
    """
    检测图像的版面布局特征

    Args:
        image: 图像数组 (RGB)

    Returns:
        布局特征字典
    """
    height, width = image.shape[:2]

    # 计算宽高比
    aspect_ratio = width / height

    # 判断方向
    if aspect_ratio > 1.2:
        orientation = "横向"
    elif aspect_ratio < 0.8:
        orientation = "纵向"
    else:
        orientation = "正方形"

    # 计算亮度和对比度
    brightness = calculate_image_brightness(image)
    contrast = calculate_image_contrast(image)

    # 检测边缘密度（复杂度）
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    edge_density = np.sum(edges > 0) / (width * height)

    return {
        'width': width,
        'height': height,
        'aspect_ratio': aspect_ratio,
        'orientation': orientation,
        'brightness': brightness,
        'contrast': contrast,
        'complexity': edge_density
    }


def image_to_base64(image: np.ndarray) -> str:
    """
    将图像转换为 base64 字符串（用于 HTML 嵌入）

    Args:
        image: 图像数组 (RGB)

    Returns:
        base64 编码的图像字符串
    """
    import base64

    # 转换为 PIL Image
    pil_image = Image.fromarray(image)

    # 保存到字节流
    buffer = io.BytesIO()
    pil_image.save(buffer, format='PNG')
    buffer.seek(0)

    # 编码为 base64
    img_base64 = base64.b64encode(buffer.read()).decode('utf-8')

    return f"data:image/png;base64,{img_base64}"


def create_color_palette_image(colors: List[Tuple[int, int, int]],
                               width: int = 500,
                               height: int = 100) -> np.ndarray:
    """
    创建颜色色板图像

    Args:
        colors: 颜色列表 [(r, g, b), ...]
        width: 图像宽度
        height: 图像高度

    Returns:
        色板图像数组
    """
    num_colors = len(colors)
    if num_colors == 0:
        return np.zeros((height, width, 3), dtype=np.uint8)

    palette = np.zeros((height, width, 3), dtype=np.uint8)
    block_width = width // num_colors

    for i, color in enumerate(colors):
        x_start = i * block_width
        x_end = (i + 1) * block_width if i < num_colors - 1 else width
        palette[:, x_start:x_end] = color

    return palette
