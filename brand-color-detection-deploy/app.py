"""
品牌色彩检测智能体 - Web 应用 (iOS 风格)
"""

import streamlit as st
import sys
import os
from pathlib import Path
import json
import logging
import io

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent))

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 页面配置
st.set_page_config(
    page_title="品牌色彩检测",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# iOS 风格 CSS
st.markdown("""
<style>
    /* 全局字体和背景 */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', 'Roboto', sans-serif;
        background: linear-gradient(135deg, #f5f7fa 0%, #ffffff 100%);
    }

    /* 隐藏 Streamlit 默认元素 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* 主容器 */
    .main .block-container {
        padding: 3rem 5rem;
        max-width: 1400px;
        margin: 0 auto;
    }

    /* 标题样式 */
    .main-title {
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }

    .sub-title {
        font-size: 1.4rem;
        color: #8e8e93;
        text-align: center;
        margin-bottom: 3rem;
        font-weight: 400;
    }

    /* 卡片样式 */
    .ios-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 2.5rem;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
        margin: 1.5rem 0;
        border: 1px solid rgba(0, 0, 0, 0.05);
    }

    .ios-card:hover {
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.12);
        transform: translateY(-2px);
        transition: all 0.3s ease;
    }

    /* 上传区域 */
    .upload-section {
        background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
        border: 2px dashed #667eea;
        border-radius: 20px;
        padding: 3rem;
        text-align: center;
        margin: 2rem 0;
    }

    .upload-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
    }

    .upload-text {
        font-size: 1.4rem;
        color: #667eea;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }

    .upload-hint {
        font-size: 1.1rem;
        color: #8e8e93;
    }

    /* 评分卡片 */
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 25px;
        padding: 3rem;
        text-align: center;
        color: white;
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.3);
    }

    .score-number {
        font-size: 6rem;
        font-weight: 700;
        line-height: 1;
        margin-bottom: 1rem;
    }

    .score-label {
        font-size: 1.6rem;
        opacity: 0.9;
        font-weight: 500;
    }

    .score-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.25);
        backdrop-filter: blur(10px);
        padding: 0.8rem 2rem;
        border-radius: 20px;
        font-size: 1.3rem;
        font-weight: 600;
        margin-top: 1rem;
    }

    /* 颜色色块 */
    .color-block {
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 5px 20px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }

    .color-block:hover {
        transform: scale(1.05);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
    }

    .color-info {
        font-size: 1.2rem;
        font-weight: 600;
        margin-top: 0.8rem;
    }

    .color-hex {
        font-family: 'SF Mono', 'Monaco', monospace;
        font-size: 1.1rem;
        color: #8e8e93;
        margin-top: 0.3rem;
    }

    /* 品牌选择按钮 */
    .brand-selector {
        display: flex;
        gap: 1rem;
        justify-content: center;
        margin: 2rem 0;
    }

    .brand-button {
        background: white;
        border: 2px solid #e5e5ea;
        border-radius: 15px;
        padding: 1.2rem 2.5rem;
        font-size: 1.2rem;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
    }

    .brand-button:hover {
        background: #667eea;
        color: white;
        border-color: #667eea;
        transform: translateY(-2px);
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.3);
    }

    .brand-button-active {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-color: transparent;
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.3);
    }

    /* Metric 样式优化 */
    [data-testid="stMetric"] {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 5px 20px rgba(0, 0, 0, 0.08);
    }

    [data-testid="stMetricLabel"] {
        font-size: 1.1rem;
        color: #8e8e93;
        font-weight: 500;
    }

    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #1d1d1f;
    }

    /* 按钮样式 */
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 15px;
        padding: 1rem 3rem;
        font-size: 1.2rem;
        font-weight: 600;
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.3);
        transition: all 0.3s ease;
    }

    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(102, 126, 234, 0.4);
    }

    /* Expander 样式 */
    .streamlit-expanderHeader {
        font-size: 1.2rem;
        font-weight: 600;
        color: #1d1d1f;
        background: white;
        border-radius: 12px;
        padding: 1rem;
    }

    /* Tab 样式 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background: transparent;
    }

    .stTabs [data-baseweb="tab"] {
        background: white;
        border-radius: 12px;
        padding: 1rem 2rem;
        font-size: 1.2rem;
        font-weight: 600;
        color: #8e8e93;
        border: none;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.3);
    }

    /* 文字大小调整 */
    p, li, span {
        font-size: 1.1rem;
        line-height: 1.6;
        color: #1d1d1f;
    }

    h1 {
        font-size: 2.8rem;
        font-weight: 700;
        color: #1d1d1f;
        margin-bottom: 1.5rem;
    }

    h2 {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1d1d1f;
        margin-bottom: 1.2rem;
    }

    h3 {
        font-size: 1.8rem;
        font-weight: 600;
        color: #1d1d1f;
        margin-bottom: 1rem;
    }

    /* Info/Success/Warning/Error 盒子 */
    .stAlert {
        border-radius: 15px;
        padding: 1.5rem;
        font-size: 1.2rem;
        border: none;
    }

    /* 分隔线 */
    hr {
        margin: 3rem 0;
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #e5e5ea, transparent);
    }
</style>
""", unsafe_allow_html=True)

def load_brand_profiles():
      """加载所有品牌档案"""
      import os

      # 获取当前文件所在目录
      current_dir = Path(__file__).parent
      profiles_dir = current_dir / "data" / "brand_profiles"

      # 显示调试信息
      st.info(f"🔍 DEBUG 信息：")
      st.write(f"• 当前文件: {__file__}")
      st.write(f"• 当前目录: {current_dir}")
      st.write(f"• 查找路径: {profiles_dir}")
      st.write(f"• 路径存在? {profiles_dir.exists()}")

      # 如果路径不存在，尝试列出当前目录内容
      if not profiles_dir.exists():
          st.write(f"• 当前目录内容:")
          try:
              for item in current_dir.iterdir():
                  st.write(f"  - {item.name}")
          except Exception as e:
              st.write(f"  无法列出: {e}")

      profiles = {}

      if profiles_dir.exists():
          json_files = list(profiles_dir.glob("*.json"))
          st.success(f"✅ 找到 {len(json_files)} 个品牌配置文件")

          for json_file in json_files:
              try:
                  with open(json_file, 'r', encoding='utf-8') as f:
                      data = json.load(f)
                      profiles[data['brand_id']] = data
                      st.write(f"  ✓ 加载: {data.get('brand_name', data['brand_id'])}")
              except Exception as e:
                  st.error(f"❌ 加载失败 {json_file.name}: {e}")
      else:
          st.error(f"❌ 品牌配置目录不存在: {profiles_dir}")

          # 尝试其他可能的路径
          st.write("🔍 尝试其他路径...")

          # 尝试从当前工作目录查找
          cwd = Path(os.getcwd())
          st.write(f"• 当前工作目录: {cwd}")

          alt_paths = [
              cwd / "data" / "brand_profiles",
              cwd / "brand-color-detection-deploy" / "data" / "brand_profiles",
              Path("/app/ai-club/brand-color-detection-deploy/data/brand_profiles"),
          ]

          for alt_path in alt_paths:
              st.write(f"• 尝试: {alt_path}")
              st.write(f"  存在? {alt_path.exists()}")
              if alt_path.exists():
                  st.success(f"✅ 找到了！使用此路径")
                  profiles_dir = alt_path
                  json_files = list(profiles_dir.glob("*.json"))
                  st.write(f"  包含 {len(json_files)} 个 JSON 文件")

                  for json_file in json_files:
                      try:
                          with open(json_file, 'r', encoding='utf-8') as f:
                              data = json.load(f)
                              profiles[data['brand_id']] = data
                      except Exception as e:
                          st.error(f"加载失败: {e}")
                  break

      return profiles

def detect_colors_simple(image, brand_data):
    """简化版颜色检测"""
    try:
        from PIL import Image
        import numpy as np
        from sklearn.cluster import KMeans

        img = Image.open(image)
        img = img.convert('RGB')
        img.thumbnail((400, 400))

        pixels = np.array(img).reshape(-1, 3)
        kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
        kmeans.fit(pixels)

        labels = kmeans.labels_
        unique, counts = np.unique(labels, return_counts=True)

        colors = []
        total = len(labels)

        for idx, count in zip(unique, counts):
            rgb = kmeans.cluster_centers_[idx].astype(int)
            ratio = count / total

            if ratio >= 0.03:
                colors.append({
                    'rgb': rgb.tolist(),
                    'hex': '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2]),
                    'ratio': ratio
                })

        colors.sort(key=lambda x: x['ratio'], reverse=True)
        return colors

    except Exception as e:
        st.error(f"颜色提取失败: {e}")
        return []

def calculate_simple_score(material_colors, brand_colors):
    """简化版评分计算"""
    def color_distance(c1, c2):
        return np.sqrt(sum((a - b) ** 2 for a, b in zip(c1, c2)))

    import numpy as np

    total_score = 0
    matched_colors = []

    for mat_color in material_colors:
        mat_rgb = mat_color['rgb']
        mat_ratio = mat_color['ratio']

        min_dist = float('inf')
        best_match = None

        for brand_color in brand_colors:
            brand_rgb = brand_color['rgb']
            dist = color_distance(mat_rgb, brand_rgb)

            if dist < min_dist:
                min_dist = dist
                best_match = brand_color

        if min_dist < 30:
            score = 100
        elif min_dist < 60:
            score = 80
        elif min_dist < 100:
            score = 60
        else:
            score = 40

        total_score += score * mat_ratio

        matched_colors.append({
            'material': mat_color,
            'matched': best_match,
            'distance': min_dist,
            'score': score
        })

    return total_score, matched_colors

def generate_optimization_suggestions(matched_colors, brand_data, overall_score):
    """生成优化建议"""
    suggestions = []

    # 1. 根据总体评分给出整体建议
    if overall_score >= 90:
        suggestions.append({
            'type': 'success',
            'title': '✅ 品牌一致性优秀',
            'content': '当前物料完全符合品牌色彩规范，可以直接使用。'
        })
    elif overall_score >= 75:
        suggestions.append({
            'type': 'info',
            'title': '👍 整体表现良好',
            'content': '物料基本符合品牌规范，建议微调以下细节以达到最佳效果。'
        })
    elif overall_score >= 60:
        suggestions.append({
            'type': 'warning',
            'title': '⚠️ 需要优化',
            'content': '物料与品牌规范存在明显偏差，建议参考以下建议进行修改。'
        })
    else:
        suggestions.append({
            'type': 'error',
            'title': '❌ 急需改进',
            'content': '物料严重偏离品牌规范，必须重新设计。请仔细阅读以下建议。'
        })

    # 2. 针对每个颜色的匹配问题给出具体建议
    major_issues = []
    for i, match in enumerate(matched_colors[:5], 1):
        mat = match['material']
        matched_brand = match['matched']
        dist = match['distance']
        score = match['score']

        if score < 80:  # 只对分数较低的颜色给建议
            if matched_brand:
                issue = {
                    'color_hex': mat['hex'],
                    'ratio': mat['ratio'] * 100,
                    'suggestion': ''
                }

                if dist > 100:
                    issue['suggestion'] = f"颜色 {mat['hex']} (占比 {mat['ratio']*100:.1f}%) 与品牌色偏差很大。建议替换为品牌色 **{matched_brand['name']}** ({matched_brand['hex']})，或选择其他品牌色系。"
                elif dist > 60:
                    issue['suggestion'] = f"颜色 {mat['hex']} (占比 {mat['ratio']*100:.1f}%) 与品牌色 **{matched_brand['name']}** 相似但有偏差。建议调整为标准品牌色 {matched_brand['hex']}。"

                if issue['suggestion']:
                    major_issues.append(issue)

    if major_issues:
        suggestions.append({
            'type': 'warning',
            'title': '🎨 颜色调整建议',
            'content': major_issues
        })

    # 3. 检查颜色占比是否符合规范
    color_rules = brand_data.get('color_rules', {})
    if color_rules:
        # 统计各类别颜色的占比
        category_ratios = {}
        for match in matched_colors:
            if match['matched']:
                category = match['matched'].get('category', '未分类')
                category_ratios[category] = category_ratios.get(category, 0) + match['material']['ratio']

        ratio_issues = []
        for category, rules in color_rules.items():
            actual_ratio = category_ratios.get(category, 0)
            min_ratio = rules.get('min_ratio', 0)
            max_ratio = rules.get('max_ratio', 1)

            if actual_ratio < min_ratio:
                diff = (min_ratio - actual_ratio) * 100
                ratio_issues.append(
                    f"**{category}** 占比偏低（当前 {actual_ratio*100:.1f}%，建议 {min_ratio*100:.0f}%-{max_ratio*100:.0f}%）。建议增加 {diff:.1f}% 的{category}。"
                )
            elif actual_ratio > max_ratio:
                diff = (actual_ratio - max_ratio) * 100
                ratio_issues.append(
                    f"**{category}** 占比过高（当前 {actual_ratio*100:.1f}%，建议 {min_ratio*100:.0f}%-{max_ratio*100:.0f}%）。建议减少 {diff:.1f}% 的{category}。"
                )

        if ratio_issues:
            suggestions.append({
                'type': 'warning',
                'title': '📊 色彩占比建议',
                'content': ratio_issues
            })
        else:
            suggestions.append({
                'type': 'success',
                'title': '✅ 色彩占比合规',
                'content': '各类别颜色的占比均符合品牌规范。'
            })

    # 4. 提供品牌色使用建议
    brand_color_used = any(
        match['matched'] and match['matched'].get('category') == '品牌色'
        for match in matched_colors
    )

    if not brand_color_used and overall_score < 90:
        suggestions.append({
            'type': 'info',
            'title': '💡 品牌识别度建议',
            'content': f"建议在物料中添加品牌主色（如 {brand_data.get('colors', [{}])[0].get('name', '品牌色')}），以增强品牌识别度。"
        })

    return suggestions

def calculate_multidimensional_score(
    material_colors,
    brand_data,
    image,
    use_clip=True,
    use_text_detection=True
):
    """
    计算五维度评分

    Returns:
        {
            'overall_score': float,  # 综合分数 0-100
            'color_score': float,  # 颜色分数 0-100
            'semantic_score': float,  # 语义分数 0-100
            'style_score': float,  # 风格分数 0-100
            'text_score': float,  # 文字/字体分数 0-100
            'layout_score': float,  # 排版分数 0-100
            'matched_colors': list,  # 颜色匹配详情
            'semantic_details': dict,  # 语义分析详情
            'style_details': dict,  # 风格分析详情
            'text_details': dict,  # 文字分析详情
            'layout_details': dict,  # 排版分析详情
            'score_breakdown': dict  # 分数分解
        }
    """
    import numpy as np
    from PIL import Image as PILImage

    # 1. 颜色检测（基础，必须）
    brand_colors = brand_data.get('colors', [])
    color_score, matched_colors = calculate_simple_score(material_colors, brand_colors)

    result = {
        'color_score': color_score,
        'matched_colors': matched_colors,
        'semantic_score': 0,
        'style_score': 0,
        'text_score': 0,
        'layout_score': 0,
        'semantic_details': {},
        'style_details': {},
        'text_details': {},
        'layout_details': {},
    }

    # 打开图像（统一处理）
    try:
        if isinstance(image, bytes):
            pil_image = PILImage.open(io.BytesIO(image))
        else:
            image.seek(0)  # 重置文件指针
            pil_image = PILImage.open(image)
    except Exception as e:
        logger.error(f"图像加载失败: {e}")
        pil_image = None

    # 2. 文字/字体检测
    text_items = []
    if use_text_detection and pil_image:
        try:
            logger.info("开始文字检测...")
            text_detector = load_text_detector()

            if text_detector is None:
                logger.warning("文字检测器加载失败，跳过文字检测")
            else:
                # 提取文字
                text_items = text_detector.extract_text(pil_image)
                logger.info(f"检测到 {len(text_items)} 个文字区域")

                # 字体检测
                brand_fonts = brand_data.get('fonts', {})
                font_result = text_detector.detect_font_compliance(
                    pil_image,
                    brand_fonts,
                    text_items
                )

                result['text_score'] = font_result['font_score']
                result['text_details'] = font_result
                logger.info(f"文字分数: {result['text_score']:.1f}")

        except Exception as e:
            logger.warning(f"文字检测失败: {e}")
            result['text_score'] = 100  # 无文字时默认满分
            result['text_details'] = {'has_text': False}

    # 3. 排版检测
    if use_text_detection and pil_image and text_items:
        try:
            from src.detection.layout_detector import create_layout_detector

            logger.info("开始排版检测...")
            layout_detector = create_layout_detector()

            layout_rules = brand_data.get('layout_rules', {})
            layout_result = layout_detector.detect_layout_compliance(
                pil_image,
                text_items,
                layout_rules
            )

            result['layout_score'] = layout_result['layout_score']
            result['layout_details'] = layout_result
            logger.info(f"排版分数: {result['layout_score']:.1f}")

        except Exception as e:
            logger.warning(f"排版检测失败: {e}")
            result['layout_score'] = 100  # 无文字时默认满分
            result['layout_details'] = {}
    else:
        result['layout_score'] = 100  # 无文字时默认满分

    # 4. CLIP 语义和风格检测
    if use_clip and pil_image:
        try:
            # 使用缓存的检测器
            detector = load_clip_model()

            if detector is None:
                logger.warning("CLIP 模型加载失败，跳过语义检测")
                result['semantic_score'] = 0
                result['style_score'] = 0
            else:
                # 获取品牌关键词
                brand_keywords = brand_data.get('visual_keywords', [])
                style_keywords = brand_data.get('style_features', {}).get('style_keywords', [])

                # 语义检测
                if brand_keywords:
                    logger.info("开始 CLIP 语义检测...")
                    semantic_result = detector.detect_semantic_similarity(
                        pil_image,
                        brand_keywords
                    )
                    result['semantic_score'] = semantic_result['overall_score']
                    result['semantic_details'] = semantic_result
                    logger.info(f"语义分数: {result['semantic_score']:.1f}")

                # 风格检测
                if style_keywords:
                    logger.info("开始 CLIP 风格检测...")
                    style_result = detector.detect_style_consistency(
                        pil_image,
                        style_keywords=style_keywords
                    )
                    result['style_score'] = style_result['style_score']
                    result['style_details'] = style_result
                    logger.info(f"风格分数: {result['style_score']:.1f}")

        except Exception as e:
            logger.warning(f"CLIP 检测失败: {e}")
            import traceback
            traceback.print_exc()

    # 5. 计算综合分数 - 五维度加权
    # 基础权重：颜色 30% + 语义 25% + 风格 20% + 文字 15% + 排版 10%
    weights = {
        'color': 0.30,
        'semantic': 0.25,
        'style': 0.20,
        'text': 0.15,
        'layout': 0.10
    }

    # 动态调整权重
    has_text = result['text_details'].get('has_text', False)

    if not has_text:
        # 无文字：重新分配文字和排版权重
        weights['color'] = 0.40
        weights['semantic'] = 0.35
        weights['style'] = 0.25
        weights['text'] = 0
        weights['layout'] = 0

    if not use_clip or (result['semantic_score'] == 0 and result['style_score'] == 0):
        # 未启用 AI：重新分配语义和风格权重
        if has_text:
            weights['color'] = 0.50
            weights['text'] = 0.30
            weights['layout'] = 0.20
            weights['semantic'] = 0
            weights['style'] = 0
        else:
            weights['color'] = 1.0
            weights['semantic'] = 0
            weights['style'] = 0
            weights['text'] = 0
            weights['layout'] = 0

    # 计算总分
    overall_score = (
        result['color_score'] * weights['color'] +
        result['semantic_score'] * weights['semantic'] +
        result['style_score'] * weights['style'] +
        result['text_score'] * weights['text'] +
        result['layout_score'] * weights['layout']
    )

    result['overall_score'] = overall_score
    result['score_breakdown'] = weights

    return result

@st.cache_resource
def load_clip_model():
    """缓存 CLIP 模型加载"""
    try:
        from src.detection.semantic_detector import create_semantic_detector
        detector = create_semantic_detector()
        # 触发模型加载
        detector._load_model()
        return detector
    except Exception as e:
        logger.error(f"CLIP 模型加载失败: {e}")
        return None

@st.cache_resource
def load_text_detector():
    """缓存 EasyOCR 文字检测器加载"""
    try:
        from src.detection.text_detector import create_text_detector
        logger.info("首次加载 EasyOCR 模型，请稍候...")
        detector = create_text_detector(use_gpu=False)
        # 触发模型加载
        detector._load_ocr()
        logger.info("EasyOCR 模型加载完成并已缓存")
        return detector
    except Exception as e:
        logger.error(f"EasyOCR 模型加载失败: {e}")
        return None

def main():
    # 标题
    st.markdown('<div class="main-title">🎨 品牌色彩检测</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Anker Innovations 品牌一致性智能检测系统</div>', unsafe_allow_html=True)

    # 加载品牌档案
    profiles = load_brand_profiles()

    if not profiles:
        st.error("❌ 未找到品牌档案！")
        return

    # 品牌选择（大按钮式）
    st.markdown("## 选择品牌")

    brand_options = {
        "Anker Innovations": "anker_complete",
        "Anker": "anker_brand",
        "eufy": "eufy",
        "soundcore": "soundcore"
    }

    cols = st.columns(4)
    selected_brand_name = None

    # 使用 session state 保存选择的品牌
    if 'selected_brand' not in st.session_state:
        st.session_state.selected_brand = "Anker"

    for i, (brand_name, brand_id) in enumerate(brand_options.items()):
        with cols[i]:
            if st.button(
                brand_name,
                key=f"brand_{brand_id}",
                width="stretch",
                type="primary" if st.session_state.selected_brand == brand_name else "secondary"
            ):
                st.session_state.selected_brand = brand_name

    selected_brand_id = brand_options[st.session_state.selected_brand]
    brand_data = profiles[selected_brand_id]

    st.markdown("---")

    # 主内容区 - 上传和检测
    st.markdown("## 上传物料进行检测")

    # CLIP 检测开关
    col_upload, col_clip = st.columns([3, 1])

    with col_clip:
        use_clip = st.checkbox(
            "启用 AI 语义分析",
            value=True,
            help="使用 CLIP 模型进行语义和风格检测（需要额外计算时间）"
        )

    with col_upload:
        # 上传区域
        uploaded_file = st.file_uploader(
            "选择图片文件",
            type=['png', 'jpg', 'jpeg'],
            help="支持 PNG、JPG 格式，建议大小 < 10MB",
            label_visibility="collapsed"
        )

    if uploaded_file is not None:
        st.markdown("---")

        # 显示图片和结果
        col_img, col_result = st.columns([1, 1], gap="large")

        with col_img:
            st.markdown("### 📸 上传的物料")
            st.image(uploaded_file, width="stretch")

        with col_result:
            st.markdown("### 🎨 提取的主要颜色")

            with st.spinner("正在分析颜色..."):
                material_colors = detect_colors_simple(uploaded_file, brand_data)

                if material_colors:
                    for color in material_colors[:5]:
                        st.markdown(
                            f'<div class="color-block" style="background: linear-gradient(135deg, {color["hex"]} 0%, {color["hex"]}dd 100%);">'
                            f'<div class="color-info" style="color: {"white" if sum(color["rgb"]) < 400 else "#1d1d1f"};">'
                            f'{color["hex"]}'
                            f'</div>'
                            f'<div class="color-hex" style="color: {"rgba(255,255,255,0.8)" if sum(color["rgb"]) < 400 else "#8e8e93"};">'
                            f'占比: {color["ratio"]*100:.1f}%'
                            f'</div>'
                            f'</div>',
                            unsafe_allow_html=True
                        )

        # 评分结果
        if material_colors:
            st.markdown("---")
            st.markdown("## 📊 检测结果")

            # 使用五维度评分
            with st.spinner("正在进行五维度分析..." if use_clip else "正在进行颜色和文字检测..."):
                result = calculate_multidimensional_score(
                    material_colors,
                    brand_data,
                    uploaded_file,
                    use_clip=use_clip,
                    use_text_detection=True  # 始终启用文字检测
                )

            score = result['overall_score']
            matched_colors = result['matched_colors']
            color_score = result['color_score']
            semantic_score = result['semantic_score']
            style_score = result['style_score']
            text_score = result['text_score']
            layout_score = result['layout_score']
            score_breakdown = result['score_breakdown']

            # 大分数卡片
            col1, col2, col3 = st.columns([2, 1, 1], gap="large")

            with col1:
                # 评级判断
                if score >= 90:
                    badge = "🎉 优秀"
                    badge_color = "rgba(52, 199, 89, 0.15)"
                elif score >= 75:
                    badge = "👍 良好"
                    badge_color = "rgba(0, 122, 255, 0.15)"
                elif score >= 60:
                    badge = "⚠️ 中等"
                    badge_color = "rgba(255, 149, 0, 0.15)"
                else:
                    badge = "❌ 需改进"
                    badge_color = "rgba(255, 59, 48, 0.15)"

                st.markdown(
                    f'<div class="score-card">'
                    f'<div class="score-number">{score:.0f}</div>'
                    f'<div class="score-label">总体评分</div>'
                    f'<div class="score-badge">{badge}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            with col2:
                st.metric("品牌", st.session_state.selected_brand)
                st.metric("检测颜色", len(material_colors))

            with col3:
                categories = set()
                for mc in matched_colors:
                    if mc['matched']:
                        categories.add(mc['matched'].get('category', '未分类'))

                st.metric("匹配类别", len(categories))
                st.metric("品牌颜色", len(brand_data.get('colors', [])))

            # 五维度分数展示
            st.markdown("---")
            st.markdown("### 📈 五维度评分")

            # 第一行：颜色、语义、风格
            col_dim1, col_dim2, col_dim3 = st.columns(3)

            with col_dim1:
                st.markdown(
                    f'<div style="text-align: center; padding: 1.5rem; background: white; '
                    f'border-radius: 15px; box-shadow: 0 5px 20px rgba(0,0,0,0.08);">'
                    f'<div style="font-size: 3rem; font-weight: 700; color: #667eea;">{color_score:.0f}</div>'
                    f'<div style="font-size: 1.2rem; color: #8e8e93; margin-top: 0.5rem;">🎨 颜色</div>'
                    f'<div style="font-size: 0.9rem; color: #8e8e93; margin-top: 0.3rem;">权重 {score_breakdown.get("color", 0)*100:.0f}%</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            with col_dim2:
                if use_clip and semantic_score > 0:
                    st.markdown(
                        f'<div style="text-align: center; padding: 1.5rem; background: white; '
                        f'border-radius: 15px; box-shadow: 0 5px 20px rgba(0,0,0,0.08);">'
                        f'<div style="font-size: 3rem; font-weight: 700; color: #764ba2;">{semantic_score:.0f}</div>'
                        f'<div style="font-size: 1.2rem; color: #8e8e93; margin-top: 0.5rem;">🧠 语义</div>'
                        f'<div style="font-size: 0.9rem; color: #8e8e93; margin-top: 0.3rem;">权重 {score_breakdown.get("semantic", 0)*100:.0f}%</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.info("未启用语义检测")

            with col_dim3:
                if use_clip and style_score > 0:
                    st.markdown(
                        f'<div style="text-align: center; padding: 1.5rem; background: white; '
                        f'border-radius: 15px; box-shadow: 0 5px 20px rgba(0,0,0,0.08);">'
                        f'<div style="font-size: 3rem; font-weight: 700; color: #48C8F0;">{style_score:.0f}</div>'
                        f'<div style="font-size: 1.2rem; color: #8e8e93; margin-top: 0.5rem;">✨ 风格</div>'
                        f'<div style="font-size: 0.9rem; color: #8e8e93; margin-top: 0.3rem;">权重 {score_breakdown.get("style", 0)*100:.0f}%</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.info("未启用风格检测")

            # 第二行：文字、排版
            col_dim4, col_dim5, col_dim6 = st.columns(3)

            with col_dim4:
                text_details = result.get('text_details', {})
                has_text = text_details.get('has_text', False)
                if has_text:
                    st.markdown(
                        f'<div style="text-align: center; padding: 1.5rem; background: white; '
                        f'border-radius: 15px; box-shadow: 0 5px 20px rgba(0,0,0,0.08);">'
                        f'<div style="font-size: 3rem; font-weight: 700; color: #FF9500;">{text_score:.0f}</div>'
                        f'<div style="font-size: 1.2rem; color: #8e8e93; margin-top: 0.5rem;">✍️ 文字</div>'
                        f'<div style="font-size: 0.9rem; color: #8e8e93; margin-top: 0.3rem;">权重 {score_breakdown.get("text", 0)*100:.0f}%</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.info("无文字内容")

            with col_dim5:
                if has_text:
                    st.markdown(
                        f'<div style="text-align: center; padding: 1.5rem; background: white; '
                        f'border-radius: 15px; box-shadow: 0 5px 20px rgba(0,0,0,0.08);">'
                        f'<div style="font-size: 3rem; font-weight: 700; color: #34C759;">{layout_score:.0f}</div>'
                        f'<div style="font-size: 1.2rem; color: #8e8e93; margin-top: 0.5rem;">📐 排版</div>'
                        f'<div style="font-size: 0.9rem; color: #8e8e93; margin-top: 0.3rem;">权重 {score_breakdown.get("layout", 0)*100:.0f}%</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.info("无排版内容")

            with col_dim6:
                # 显示总体权重说明
                st.markdown(
                    f'<div style="padding: 1.5rem; background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%); '
                    f'border-radius: 15px;">'
                    f'<div style="font-size: 1rem; color: #1d1d1f; font-weight: 600;">评分说明</div>'
                    f'<div style="font-size: 0.9rem; color: #8e8e93; margin-top: 0.5rem;">'
                    f'五维度动态加权<br>'
                    f'根据物料特点<br>'
                    f'自动调整权重'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            # 详情展开区域
            st.markdown("---")
            st.markdown("### 🔍 详细分析")

            # 语义分析详情
            if use_clip and semantic_score > 0 and result.get('semantic_details'):
                with st.expander("🧠 语义分析详情", expanded=True):
                    semantic_details = result['semantic_details']

                    # 图像内容识别
                    if semantic_details.get('image_description'):
                        st.success(f"**图像内容**: {semantic_details['image_description']}")

                    st.markdown(f"**品牌一致性**: {semantic_details.get('brand_alignment', 'N/A')}")

                    if semantic_details.get('keyword_scores'):
                        st.markdown("**关键词匹配度**:")
                        for keyword, score_val in semantic_details['keyword_scores'].items():
                            st.progress(score_val, text=f"{keyword}: {score_val*100:.1f}%")

                    # 显示语义建议
                    if semantic_details.get('suggestions'):
                        st.markdown("**语义建议**:")
                        for sug in semantic_details['suggestions']:
                            st.markdown(f"- {sug}")

            # 风格分析详情
            if use_clip and style_score > 0 and result.get('style_details'):
                with st.expander("✨ 风格分析详情"):
                    style_details = result['style_details']
                    st.markdown(f"**风格描述**: {style_details.get('style_description', 'N/A')}")

                    if style_details.get('style_keywords_match'):
                        st.markdown("**风格关键词匹配**:")
                        for keyword, score_val in style_details['style_keywords_match'].items():
                            st.progress(score_val, text=f"{keyword}: {score_val*100:.1f}%")

            # 文字检测详情
            if has_text:
                with st.expander("✍️ 文字/字体分析详情"):
                    text_details = result['text_details']
                    st.markdown(f"**检测到文字区域**: {text_details.get('text_count', 0)} 个")
                    st.markdown(f"**字体风格匹配**: {'✅ 符合' if text_details.get('font_style_match') else '❌ 不符合'}")

                    # 显示字体建议
                    if text_details.get('suggestions'):
                        st.markdown("**字体建议**:")
                        for sug in text_details['suggestions']:
                            st.warning(sug)

                    # 显示检测到的文字
                    if text_details.get('font_analysis'):
                        st.markdown("**文字列表**:")
                        for i, analysis in enumerate(text_details['font_analysis'][:5], 1):
                            st.markdown(f"{i}. {analysis['text']} - {'✅ 匹配' if analysis.get('style_match') else '⚠️ 不匹配'}")

            # 排版分析详情
            if has_text:
                with st.expander("📐 排版分析详情"):
                    layout_details = result.get('layout_details', {})

                    # 显示各项排版分数
                    col_layout1, col_layout2 = st.columns(2)
                    with col_layout1:
                        st.metric("对齐分数", f"{layout_details.get('alignment_score', 0):.0f}")
                        st.metric("间距分数", f"{layout_details.get('spacing_score', 0):.0f}")
                        st.metric("层级分数", f"{layout_details.get('hierarchy_score', 0):.0f}")

                    with col_layout2:
                        st.metric("平衡分数", f"{layout_details.get('balance_score', 0):.0f}")
                        st.metric("留白分数", f"{layout_details.get('whitespace_score', 0):.0f}")

                    # 显示排版建议
                    if layout_details.get('suggestions'):
                        st.markdown("**排版建议**:")
                        for sug in layout_details['suggestions']:
                            st.info(sug)

            # 详细匹配分析
            st.markdown("---")
            st.markdown("### 🔬 颜色匹配详情")

            for i, match in enumerate(matched_colors[:5], 1):
                mat = match['material']
                matched_brand = match['matched']
                dist = match['distance']
                score_item = match['score']

                with st.expander(f"**颜色 {i}**: {mat['hex']} (占比 {mat['ratio']*100:.1f}%)", expanded=(i==1)):
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.markdown("**物料颜色**")
                        st.markdown(
                            f'<div style="background-color: {mat["hex"]}; '
                            f'height: 100px; border-radius: 12px; '
                            f'box-shadow: 0 5px 15px rgba(0,0,0,0.1);"></div>',
                            unsafe_allow_html=True
                        )
                        st.markdown(f"**{mat['hex']}**")
                        st.caption(f"占比: {mat['ratio']*100:.1f}%")

                    with col2:
                        if matched_brand:
                            st.markdown("**匹配品牌色**")
                            st.markdown(
                                f'<div style="background-color: {matched_brand["hex"]}; '
                                f'height: 100px; border-radius: 12px; '
                                f'box-shadow: 0 5px 15px rgba(0,0,0,0.1);"></div>',
                                unsafe_allow_html=True
                            )
                            st.markdown(f"**{matched_brand['name']}**")
                            st.caption(f"{matched_brand['hex']}")

                    with col3:
                        st.markdown("**匹配度**")
                        st.metric("颜色距离", f"{dist:.0f}")
                        st.metric("得分", f"{score_item}/100")

                        if score_item >= 90:
                            st.success("✅ 完美匹配")
                        elif score_item >= 70:
                            st.info("👍 良好匹配")
                        else:
                            st.warning("⚠️ 偏差较大")

            # 优化建议
            st.markdown("---")
            st.markdown("### 💡 优化建议")

            suggestions = generate_optimization_suggestions(matched_colors, brand_data, score)

            for suggestion in suggestions:
                sug_type = suggestion['type']
                sug_title = suggestion['title']
                sug_content = suggestion['content']

                # 根据类型选择合适的显示方式
                if sug_type == 'success':
                    with st.container():
                        st.success(f"**{sug_title}**")
                        if isinstance(sug_content, str):
                            st.markdown(sug_content)
                elif sug_type == 'info':
                    with st.container():
                        st.info(f"**{sug_title}**")
                        if isinstance(sug_content, str):
                            st.markdown(sug_content)
                elif sug_type == 'warning':
                    with st.container():
                        st.warning(f"**{sug_title}**")
                        if isinstance(sug_content, str):
                            st.markdown(sug_content)
                        elif isinstance(sug_content, list):
                            # 如果是列表（颜色调整建议或占比建议）
                            if sug_content and isinstance(sug_content[0], dict):
                                # 颜色调整建议
                                for issue in sug_content:
                                    st.markdown(f"- {issue['suggestion']}")
                            else:
                                # 占比建议
                                for issue in sug_content:
                                    st.markdown(f"- {issue}")
                elif sug_type == 'error':
                    with st.container():
                        st.error(f"**{sug_title}**")
                        if isinstance(sug_content, str):
                            st.markdown(sug_content)

    else:
        # 空状态 - 显示上传提示
        st.markdown(
            '<div class="upload-section">'
            '<div class="upload-icon">📤</div>'
            '<div class="upload-text">点击上方按钮上传图片</div>'
            '<div class="upload-hint">支持 PNG、JPG 格式，最大 10MB</div>'
            '</div>',
            unsafe_allow_html=True
        )

        # 使用说明
        st.markdown("## 💡 使用说明")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("### 1️⃣ 选择品牌")
            st.markdown("点击上方品牌按钮选择要检测的品牌（Anker、eufy 或 soundcore）")

        with col2:
            st.markdown("### 2️⃣ 上传物料")
            st.markdown("上传要检测的图片文件，系统会自动提取主要颜色")

        with col3:
            st.markdown("### 3️⃣ 查看结果")
            st.markdown("获得 0-100 分的评分，以及详细的颜色匹配分析")

        st.markdown("---")

        # 品牌信息卡片
        st.markdown(f"## 📋 当前品牌: {brand_data['brand_name']}")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.info(brand_data.get('description', ''))

        with col2:
            st.metric("行业", brand_data.get('industry', '未指定'))
            st.metric("品牌颜色", len(brand_data.get('colors', [])))

if __name__ == "__main__":
    main()
