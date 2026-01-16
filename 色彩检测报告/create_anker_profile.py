"""
创建 Anker 品牌档案
根据品牌指南创建完整的品牌档案
"""

import sys
sys.path.append('/Users/sijuan/Desktop/色彩检测报告')

from src.brand_profile.schema import BrandProfile, BrandColor, BrandFont, BrandTextStyle, BrandStyleFeatures
from src.brand_profile.profile_manager import BrandProfileManager
from src.utils.color_utils import hex_to_rgb, rgb_to_lab


def create_anker_brand_profile():
    """创建 Anker Innovations 品牌档案"""

    # Anker 标准色值（根据品牌指南）
    anker_colors_data = [
        {"hex": "#FFFFFF", "name": "White", "ratio": 0.40},
        {"hex": "#080A0F", "name": "Black", "ratio": 0.40},
        {"hex": "#F2F5FA", "name": "Gray 1", "ratio": 0.03},
        {"hex": "#D7E0EC", "name": "Gray 2", "ratio": 0.03},
        {"hex": "#BAC8DC", "name": "Gray 3", "ratio": 0.02},
        {"hex": "#8D9BB1", "name": "Gray 4", "ratio": 0.02},
        {"hex": "#5E6879", "name": "Gray 5", "ratio": 0.02},
        {"hex": "#333847", "name": "Gray 6", "ratio": 0.02},
        # 渐变色（Vibrant 系列）- 占比10%
        {"hex": "#7687F3", "name": "渐变蓝紫", "ratio": 0.03},
        {"hex": "#4DA8F5", "name": "渐变蓝", "ratio": 0.04},
        {"hex": "#A3DFCE", "name": "渐变青绿", "ratio": 0.03},
    ]

    # 转换颜色数据
    brand_colors = []
    for color_data in anker_colors_data:
        hex_color = color_data["hex"]
        rgb = hex_to_rgb(hex_color)
        lab = rgb_to_lab(rgb)

        brand_color = BrandColor(
            rgb=list(rgb),
            hex=hex_color,
            lab=list(lab),
            ratio=color_data["ratio"],
            name=color_data["name"]
        )
        brand_colors.append(brand_color)

    # 品牌字体信息（根据常见的科技品牌字体）
    brand_font = BrandFont(
        primary="SF Pro",  # 科技品牌常用字体
        secondary="Arial",
        style="无衬线体"
    )

    # 品牌文案风格
    text_style = BrandTextStyle(
        tone="专业、创新、简洁",
        keywords=["创新", "科技", "智能", "可靠", "能量", "终极"],
        avoid_words=["廉价", "复杂", "笨重"],
        example_texts=[
            "Seek Ultimate - 追求终极",
            "Ultimate Innovation - 终极创新",
            "Igniting Possibilities - 点燃可能性"
        ]
    )

    # 品牌风格特征
    style_features = BrandStyleFeatures(
        visual_style="现代科技、简约、渐变",
        style_keywords=[
            "科技感",
            "简洁",
            "创新",
            "能量",
            "光",
            "渐变",
            "蓝色调",
            "灰色系",
            "专业"
        ]
    )

    # 创建品牌档案
    anker_profile = BrandProfile(
        brand_id="anker_001",
        brand_name="Anker Innovations",
        colors=brand_colors,
        visual_keywords=[
            "科技",
            "创新",
            "简洁",
            "专业",
            "能量",
            "光",
            "渐变"
        ],
        fonts=brand_font,
        text_style=text_style,
        style_features=style_features,
        description="Anker Innovations 是全球领先的消费电子品牌，专注于智能充电和音频产品。品牌以'光'为核心隐喻，色彩系统包含中性色（90%）和渐变色（10%），体现科技感和创新精神。",
        industry="消费电子 / 科技"
    )

    # 验证档案
    is_valid, message = anker_profile.validate()
    if not is_valid:
        print(f"❌ 品牌档案验证失败: {message}")
        return None

    print("✅ Anker 品牌档案创建成功！")
    print(f"\n品牌名称: {anker_profile.brand_name}")
    print(f"品牌 ID: {anker_profile.brand_id}")
    print(f"颜色数量: {len(anker_profile.colors)}")
    print(f"描述: {anker_profile.description}")

    print("\n品牌颜色列表:")
    for i, color in enumerate(anker_profile.colors[:8], 1):  # 只显示前8个
        print(f"  {i}. {color.name}: {color.hex} (占比: {color.ratio*100:.1f}%)")

    print(f"\n视觉关键词: {', '.join(anker_profile.visual_keywords)}")
    print(f"文案语气: {text_style.tone}")

    # 保存到文件系统
    manager = BrandProfileManager()
    success = manager.save(anker_profile)

    if success:
        print(f"\n✅ 品牌档案已保存到: {manager.storage_dir}/anker_001.json")
    else:
        print("\n❌ 保存品牌档案失败")

    return anker_profile


if __name__ == "__main__":
    print("=" * 60)
    print("创建 Anker Innovations 品牌档案")
    print("=" * 60)
    print()

    profile = create_anker_brand_profile()

    if profile:
        print("\n" + "=" * 60)
        print("✅ 完成！品牌档案已添加到资料库")
        print("=" * 60)
