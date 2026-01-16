"""
查看所有品牌档案的工具脚本
"""

import json
from pathlib import Path
from typing import List, Dict


def load_all_brands(profiles_dir: str = "data/brand_profiles") -> List[Dict]:
    """加载所有品牌档案"""
    profiles_path = Path(profiles_dir)
    brands = []

    if not profiles_path.exists():
        print(f"❌ 品牌档案目录不存在: {profiles_dir}")
        return brands

    for json_file in sorted(profiles_path.glob("*.json")):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                brand_data = json.load(f)
                brands.append(brand_data)
        except Exception as e:
            print(f"⚠️ 无法加载 {json_file.name}: {e}")

    return brands


def print_brand_summary(brand: Dict):
    """打印品牌摘要信息"""
    print(f"\n{'='*70}")
    print(f"品牌名称: {brand['brand_name']}")
    print(f"品牌 ID: {brand['brand_id']}")

    if 'parent_brand' in brand:
        print(f"母品牌: {brand['parent_brand']}")

    print(f"描述: {brand.get('description', '无')[:80]}...")
    print(f"行业: {brand.get('industry', '未指定')}")

    # 颜色信息
    colors = brand.get('colors', [])
    print(f"\n颜色数量: {len(colors)}")

    # 按类别统计
    categories = {}
    for color in colors:
        category = color.get('category', '未分类')
        categories[category] = categories.get(category, 0) + color.get('ratio', 0)

    print("\n色彩占比:")
    for category, ratio in sorted(categories.items(), key=lambda x: x[1], reverse=True):
        print(f"  {category}: {ratio*100:.1f}%")

    # 品牌色
    brand_colors = [c for c in colors if c.get('category') == '品牌色']
    if brand_colors:
        print("\n品牌色:")
        for bc in brand_colors:
            print(f"  {bc['name']}: {bc['hex']} (占比: {bc['ratio']*100:.1f}%)")

    # 色彩规则
    if 'color_rules' in brand:
        print("\n色彩使用规则:")
        for rule_name, rule_data in brand['color_rules'].items():
            target = rule_data.get('target_ratio', 0) * 100
            tolerance = rule_data.get('tolerance', 0) * 100
            min_val = rule_data.get('min_ratio', 0) * 100 if 'min_ratio' in rule_data else target - tolerance
            max_val = rule_data.get('max_ratio', 0) * 100 if 'max_ratio' in rule_data else target + tolerance
            print(f"  {rule_name}: {min_val:.0f}% - {max_val:.0f}%")

    # 视觉关键词
    visual_keywords = brand.get('visual_keywords', [])
    if visual_keywords:
        print(f"\n视觉关键词: {', '.join(visual_keywords)}")


def compare_sub_brands(brands: List[Dict]):
    """对比子品牌"""
    sub_brands = [b for b in brands if b.get('brand_type') == 'sub_brand']

    if not sub_brands:
        return

    print(f"\n{'='*70}")
    print("子品牌对比")
    print(f"{'='*70}")

    print(f"\n{'品牌':<15} {'品牌色':<20} {'占比':<10} {'视觉主题'}")
    print("-" * 70)

    for brand in sub_brands:
        brand_name = brand['brand_name']

        # 获取品牌色
        brand_colors = [c for c in brand.get('colors', []) if c.get('category') == '品牌色']
        if brand_colors:
            bc = brand_colors[0]
            color_info = f"{bc['name']} ({bc['hex']})"
            ratio_info = f"{bc['ratio']*100:.0f}%"
        else:
            color_info = "无"
            ratio_info = "-"

        # 获取视觉主题
        style = brand.get('style_features', {}).get('visual_style', '未定义')
        style_short = style[:30] + "..." if len(style) > 30 else style

        print(f"{brand_name:<15} {color_info:<20} {ratio_info:<10} {style_short}")


def main():
    print("="*70)
    print("Anker Innovations 品牌档案查看工具")
    print("="*70)

    brands = load_all_brands()

    if not brands:
        print("\n❌ 未找到任何品牌档案")
        return

    print(f"\n✅ 找到 {len(brands)} 个品牌档案\n")

    # 打印每个品牌的详细信息
    for brand in brands:
        print_brand_summary(brand)

    # 对比子品牌
    compare_sub_brands(brands)

    print(f"\n{'='*70}")
    print("✅ 完成")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
