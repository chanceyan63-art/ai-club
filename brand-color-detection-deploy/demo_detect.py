"""
品牌色彩检测演示脚本
展示如何使用检测系统
"""

import sys
sys.path.append('/Users/sijuan/Desktop/色彩检测报告')

from src.brand_profile.profile_manager import BrandProfileManager
from src.detection.color_detector import ColorDetector


def demo_detect(image_path: str, brand_id: str = "anker_brand"):
    """
    演示检测功能

    Args:
        image_path: 要检测的图像路径
        brand_id: 品牌 ID
    """
    print("="*70)
    print("品牌色彩检测系统 - 演示")
    print("="*70)
    print()

    # 1. 加载品牌档案
    print(f"📂 加载品牌档案: {brand_id}")
    manager = BrandProfileManager()
    brand_profile = manager.load(brand_id)

    if not brand_profile:
        print(f"❌ 品牌档案不存在: {brand_id}")
        print("\n可用的品牌档案:")
        for name in manager.list_names():
            print(f"  - {name}")
        return

    print(f"✅ 已加载品牌: {brand_profile.brand_name}")
    print(f"   品牌颜色数量: {len(brand_profile.colors)}")
    print()

    # 2. 创建检测器
    print("🔧 创建颜色检测器...")
    detector = ColorDetector(brand_profile, delta_e_threshold=10.0)
    print("✅ 检测器已就绪")
    print()

    # 3. 检测物料
    print(f"🔍 检测物料: {image_path}")
    print("   提取颜色并分析...")

    try:
        result = detector.detect(image_path)
        print("✅ 检测完成")
        print()

        # 4. 显示结果
        report = detector.generate_color_report(result)
        print(report)

        # 5. 保存结果
        import json
        output_file = f"outputs/detection_result_{brand_id}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            # 注意：result 中的某些对象可能需要转换
            json.dump(result, f, ensure_ascii=False, indent=2, default=str)

        print(f"\n💾 检测结果已保存到: {output_file}")

    except Exception as e:
        print(f"❌ 检测失败: {e}")
        import traceback
        traceback.print_exc()


def list_available_brands():
    """列出所有可用的品牌"""
    print("="*70)
    print("可用的品牌档案")
    print("="*70)
    print()

    manager = BrandProfileManager()
    profiles = manager.list_all()

    if not profiles:
        print("❌ 未找到任何品牌档案")
        return

    for profile in profiles:
        print(f"品牌名称: {profile.brand_name}")
        print(f"品牌 ID: {profile.brand_id}")
        print(f"描述: {profile.description[:60]}...")
        print()


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python demo_detect.py <image_path> [brand_id]")
        print()
        print("示例:")
        print("  python demo_detect.py test_material.jpg")
        print("  python demo_detect.py test_material.jpg anker_brand")
        print("  python demo_detect.py test_material.jpg eufy")
        print()
        list_available_brands()
        sys.exit(1)

    image_path = sys.argv[1]
    brand_id = sys.argv[2] if len(sys.argv) > 2 else "anker_brand"

    demo_detect(image_path, brand_id)
