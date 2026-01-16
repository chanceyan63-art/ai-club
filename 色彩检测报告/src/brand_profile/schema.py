"""
品牌档案数据结构定义
"""

from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass, field, asdict
import json


@dataclass
class BrandColor:
    """品牌颜色"""
    rgb: List[int]  # [r, g, b]
    hex: str  # "#RRGGBB"
    lab: List[float]  # [L, a, b]
    ratio: float  # 占比 (0-1)
    name: str  # 颜色名称，如 "主红色"、"辅助蓝色"

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'BrandColor':
        return cls(**data)


@dataclass
class BrandFont:
    """品牌字体"""
    primary: str  # 主字体名称
    secondary: Optional[str] = None  # 次要字体名称
    style: Optional[str] = None  # 字体风格：衬线体/无衬线体/手写体等
    features: Optional[Dict] = None  # 字体特征向量（可选）

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'BrandFont':
        return cls(**data)


@dataclass
class BrandTextStyle:
    """品牌文案风格"""
    tone: str  # 语气：专业、友好、活力等
    keywords: List[str] = field(default_factory=list)  # 推荐关键词
    avoid_words: List[str] = field(default_factory=list)  # 禁用词汇
    example_texts: List[str] = field(default_factory=list)  # 品牌文案范例

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'BrandTextStyle':
        return cls(**data)


@dataclass
class BrandStyleFeatures:
    """品牌视觉风格特征"""
    visual_style: str  # 视觉风格描述：简约、复古、现代等
    clip_embedding: Optional[List[float]] = None  # CLIP 语义嵌入向量
    style_keywords: List[str] = field(default_factory=list)  # 风格关键词

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'BrandStyleFeatures':
        return cls(**data)


@dataclass
class BrandProfile:
    """完整的品牌档案"""
    brand_id: str  # 品牌 ID（唯一标识）
    brand_name: str  # 品牌名称
    colors: List[BrandColor]  # 品牌颜色列表
    visual_keywords: List[str] = field(default_factory=list)  # 视觉关键词
    fonts: Optional[BrandFont] = None  # 品牌字体
    text_style: Optional[BrandTextStyle] = None  # 文案风格
    style_features: Optional[BrandStyleFeatures] = None  # 风格特征
    description: str = ""  # 品牌描述
    industry: str = ""  # 所属行业
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())  # 创建时间
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())  # 更新时间
    version: str = "1.0"  # 版本号

    def to_dict(self) -> Dict:
        """转换为字典"""
        data = asdict(self)

        # 处理嵌套对象
        data['colors'] = [c.to_dict() for c in self.colors]
        if self.fonts:
            data['fonts'] = self.fonts.to_dict()
        if self.text_style:
            data['text_style'] = self.text_style.to_dict()
        if self.style_features:
            data['style_features'] = self.style_features.to_dict()

        return data

    def to_json(self, indent: int = 2) -> str:
        """转换为 JSON 字符串"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    @classmethod
    def from_dict(cls, data: Dict) -> 'BrandProfile':
        """从字典创建"""
        # 转换颜色列表
        colors = [BrandColor.from_dict(c) for c in data.get('colors', [])]

        # 转换字体信息
        fonts_data = data.get('fonts')
        fonts = BrandFont.from_dict(fonts_data) if fonts_data else None

        # 转换文案风格
        text_style_data = data.get('text_style')
        text_style = BrandTextStyle.from_dict(text_style_data) if text_style_data else None

        # 转换风格特征
        style_features_data = data.get('style_features')
        style_features = BrandStyleFeatures.from_dict(style_features_data) if style_features_data else None

        return cls(
            brand_id=data['brand_id'],
            brand_name=data['brand_name'],
            colors=colors,
            visual_keywords=data.get('visual_keywords', []),
            fonts=fonts,
            text_style=text_style,
            style_features=style_features,
            description=data.get('description', ''),
            industry=data.get('industry', ''),
            created_at=data.get('created_at', datetime.now().isoformat()),
            updated_at=data.get('updated_at', datetime.now().isoformat()),
            version=data.get('version', '1.0')
        )

    @classmethod
    def from_json(cls, json_str: str) -> 'BrandProfile':
        """从 JSON 字符串创建"""
        data = json.loads(json_str)
        return cls.from_dict(data)

    def update_timestamp(self):
        """更新时间戳"""
        self.updated_at = datetime.now().isoformat()

    def get_primary_colors(self, top_n: int = 3) -> List[BrandColor]:
        """获取主要颜色（按占比排序）"""
        sorted_colors = sorted(self.colors, key=lambda c: c.ratio, reverse=True)
        return sorted_colors[:top_n]

    def get_color_by_name(self, name: str) -> Optional[BrandColor]:
        """根据名称获取颜色"""
        for color in self.colors:
            if color.name == name:
                return color
        return None

    def add_color(self, color: BrandColor):
        """添加颜色"""
        self.colors.append(color)
        self.update_timestamp()

    def remove_color(self, name: str) -> bool:
        """删除颜色"""
        for i, color in enumerate(self.colors):
            if color.name == name:
                self.colors.pop(i)
                self.update_timestamp()
                return True
        return False

    def validate(self) -> tuple[bool, str]:
        """验证品牌档案的完整性"""
        if not self.brand_id:
            return False, "品牌 ID 不能为空"

        if not self.brand_name:
            return False, "品牌名称不能为空"

        if not self.colors or len(self.colors) == 0:
            return False, "至少需要一个品牌颜色"

        # 验证颜色占比总和
        total_ratio = sum(c.ratio for c in self.colors)
        if abs(total_ratio - 1.0) > 0.01:
            return False, f"颜色占比总和应为 1.0，当前为 {total_ratio:.2f}"

        return True, "验证通过"


def create_brand_profile_from_manual_input(
    brand_name: str,
    colors_hex: List[str],
    color_names: List[str] = None,
    visual_keywords: List[str] = None,
    font_primary: str = None,
    text_tone: str = None,
    description: str = ""
) -> BrandProfile:
    """
    从手动输入创建品牌档案（简化版）

    Args:
        brand_name: 品牌名称
        colors_hex: 颜色 HEX 列表，如 ["#FF0000", "#00FF00"]
        color_names: 颜色名称列表（可选）
        visual_keywords: 视觉关键词列表（可选）
        font_primary: 主字体名称（可选）
        text_tone: 文案语气（可选）
        description: 品牌描述（可选）

    Returns:
        BrandProfile 对象
    """
    from src.utils.color_utils import hex_to_rgb, rgb_to_lab, rgb_to_hex, get_color_name
    import uuid

    # 生成品牌 ID
    brand_id = str(uuid.uuid4())[:8]

    # 处理颜色
    brand_colors = []
    num_colors = len(colors_hex)

    for i, hex_color in enumerate(colors_hex):
        rgb = hex_to_rgb(hex_color)
        lab = rgb_to_lab(rgb)

        # 颜色名称
        if color_names and i < len(color_names):
            name = color_names[i]
        else:
            name = f"{get_color_name(rgb)}{i+1}"

        # 平均分配占比
        ratio = 1.0 / num_colors

        brand_colors.append(BrandColor(
            rgb=list(rgb),
            hex=rgb_to_hex(rgb),
            lab=list(lab),
            ratio=ratio,
            name=name
        ))

    # 创建字体信息
    fonts = BrandFont(primary=font_primary) if font_primary else None

    # 创建文案风格
    text_style = BrandTextStyle(tone=text_tone or "专业") if text_tone else None

    # 创建风格特征
    style_features = BrandStyleFeatures(
        visual_style="现代",
        style_keywords=visual_keywords or []
    ) if visual_keywords else None

    # 创建品牌档案
    profile = BrandProfile(
        brand_id=brand_id,
        brand_name=brand_name,
        colors=brand_colors,
        visual_keywords=visual_keywords or [],
        fonts=fonts,
        text_style=text_style,
        style_features=style_features,
        description=description
    )

    return profile
