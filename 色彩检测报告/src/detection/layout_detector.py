"""
排版检测模块 - 检测排版是否符合品牌规范
"""

import numpy as np
from PIL import Image
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class LayoutDetector:
    """排版检测器"""

    def __init__(self):
        """初始化排版检测器"""
        pass

    def detect_layout_compliance(
        self,
        image: Image.Image,
        text_items: List[Dict],
        layout_rules: Dict
    ) -> Dict:
        """
        检测排版是否符合品牌规范

        Args:
            image: PIL Image
            text_items: OCR 提取的文字列表
            layout_rules: 品牌排版规范
                {
                    'alignment': 'left|center|right',  # 对齐方式
                    'spacing': 'tight|normal|loose',  # 间距
                    'hierarchy': bool,  # 是否有层级关系
                    'balance': 'symmetric|asymmetric',  # 平衡性
                    'whitespace': 'minimal|moderate|generous'  # 留白
                }

        Returns:
            {
                'layout_score': float,  # 排版符合度 0-100
                'alignment_score': float,  # 对齐分数
                'spacing_score': float,  # 间距分数
                'hierarchy_score': float,  # 层级分数
                'balance_score': float,  # 平衡分数
                'whitespace_score': float,  # 留白分数
                'issues': List[str],  # 发现的问题
                'suggestions': List[str]  # 优化建议
            }
        """
        img_width, img_height = image.size

        # 1. 检测对齐方式
        alignment_score, alignment_issues = self._check_alignment(
            text_items,
            layout_rules.get('alignment', 'left'),
            img_width
        )

        # 2. 检测间距
        spacing_score, spacing_issues = self._check_spacing(
            text_items,
            layout_rules.get('spacing', 'normal')
        )

        # 3. 检测层级关系
        hierarchy_score, hierarchy_issues = self._check_hierarchy(
            text_items,
            layout_rules.get('hierarchy', True)
        )

        # 4. 检测视觉平衡
        balance_score, balance_issues = self._check_balance(
            image,
            text_items,
            layout_rules.get('balance', 'symmetric')
        )

        # 5. 检测留白
        whitespace_score, whitespace_issues = self._check_whitespace(
            image,
            text_items,
            layout_rules.get('whitespace', 'moderate')
        )

        # 合并所有问题
        all_issues = (
            alignment_issues +
            spacing_issues +
            hierarchy_issues +
            balance_issues +
            whitespace_issues
        )

        # 生成建议
        suggestions = self._generate_suggestions(
            alignment_score,
            spacing_score,
            hierarchy_score,
            balance_score,
            whitespace_score,
            layout_rules
        )

        # 计算总体排版分数（加权平均）
        layout_score = (
            alignment_score * 0.25 +
            spacing_score * 0.20 +
            hierarchy_score * 0.20 +
            balance_score * 0.20 +
            whitespace_score * 0.15
        )

        return {
            'layout_score': layout_score,
            'alignment_score': alignment_score,
            'spacing_score': spacing_score,
            'hierarchy_score': hierarchy_score,
            'balance_score': balance_score,
            'whitespace_score': whitespace_score,
            'issues': all_issues,
            'suggestions': suggestions
        }

    def _check_alignment(
        self,
        text_items: List[Dict],
        expected_alignment: str,
        img_width: int
    ) -> Tuple[float, List[str]]:
        """检查文字对齐"""
        if not text_items:
            return 100, []

        issues = []
        alignment_count = {'left': 0, 'center': 0, 'right': 0}

        for item in text_items:
            h_pos = item['position']['horizontal']
            alignment_count[h_pos] += 1

        # 找到最多的对齐方式
        dominant_alignment = max(alignment_count, key=alignment_count.get)
        dominant_count = alignment_count[dominant_alignment]
        total_count = len(text_items)

        # 计算一致性
        consistency = dominant_count / total_count if total_count > 0 else 0

        # 检查是否符合期望的对齐方式
        if dominant_alignment == expected_alignment:
            score = consistency * 100
        else:
            score = max(0, consistency * 100 - 20)  # 不符合期望，减分
            issues.append(f"文字对齐方式不统一，品牌建议使用 {expected_alignment} 对齐")

        if consistency < 0.7:
            issues.append("文字对齐不一致，建议统一对齐方式")

        return score, issues

    def _check_spacing(
        self,
        text_items: List[Dict],
        expected_spacing: str
    ) -> Tuple[float, List[str]]:
        """检查间距"""
        if len(text_items) < 2:
            return 100, []

        issues = []

        # 计算文字之间的间距
        spacings = []
        sorted_items = sorted(text_items, key=lambda x: x['position']['center_y'])

        for i in range(len(sorted_items) - 1):
            curr_bottom = max(p[1] for p in sorted_items[i]['bbox'])
            next_top = min(p[1] for p in sorted_items[i + 1]['bbox'])
            spacing = next_top - curr_bottom
            if spacing > 0:  # 只考虑正间距
                spacings.append(spacing)

        if not spacings:
            return 100, []

        avg_spacing = np.mean(spacings)
        std_spacing = np.std(spacings)

        # 判断间距一致性
        if std_spacing / avg_spacing < 0.3:  # 变异系数小于 0.3 表示一致
            consistency_score = 100
        elif std_spacing / avg_spacing < 0.5:
            consistency_score = 80
            issues.append("文字间距不够统一，建议保持一致的行间距")
        else:
            consistency_score = 60
            issues.append("文字间距差异较大，严重影响阅读体验")

        # 判断间距是否符合期望
        if expected_spacing == 'tight' and avg_spacing > 50:
            issues.append("行间距过大，品牌建议使用紧凑间距")
        elif expected_spacing == 'loose' and avg_spacing < 30:
            issues.append("行间距过小，品牌建议使用宽松间距")

        return consistency_score, issues

    def _check_hierarchy(
        self,
        text_items: List[Dict],
        expected_hierarchy: bool
    ) -> Tuple[float, List[str]]:
        """检查文字层级"""
        if not text_items or not expected_hierarchy:
            return 100, []

        issues = []

        # 按文字大小分类
        sizes = [item['size']['area'] for item in text_items]
        if not sizes:
            return 100, []

        unique_sizes = len(set([round(s, -2) for s in sizes]))  # 四舍五入到百位

        # 理想情况：2-3 个层级（标题、正文、注释）
        if unique_sizes >= 2 and unique_sizes <= 3:
            score = 100
        elif unique_sizes == 1:
            score = 60
            issues.append("文字大小单一，缺少层级关系，建议区分标题和正文")
        elif unique_sizes > 3:
            score = 75
            issues.append("文字层级过多，建议简化为 2-3 个层级")
        else:
            score = 80

        # 检查是否有明显的标题
        max_size = max(sizes)
        min_size = min(sizes)
        if max_size / min_size < 1.5:
            issues.append("标题与正文大小区分不明显，建议加大标题字号")

        return score, issues

    def _check_balance(
        self,
        image: Image.Image,
        text_items: List[Dict],
        expected_balance: str
    ) -> Tuple[float, List[str]]:
        """检查视觉平衡"""
        if not text_items:
            return 100, []

        issues = []
        img_width, img_height = image.size

        # 计算文字的视觉重心
        total_area = 0
        weighted_x = 0
        weighted_y = 0

        for item in text_items:
            area = item['size']['area']
            center_x = item['position']['center_x']
            center_y = item['position']['center_y']

            total_area += area
            weighted_x += center_x * area
            weighted_y += center_y * area

        if total_area == 0:
            return 100, []

        center_of_mass_x = weighted_x / total_area
        center_of_mass_y = weighted_y / total_area

        # 计算偏离图像中心的程度
        offset_x = abs(center_of_mass_x - img_width / 2) / (img_width / 2)
        offset_y = abs(center_of_mass_y - img_height / 2) / (img_height / 2)

        # 对称平衡：重心应接近中心
        if expected_balance == 'symmetric':
            if offset_x < 0.2 and offset_y < 0.2:
                score = 100
            elif offset_x < 0.4 and offset_y < 0.4:
                score = 80
                issues.append("版面略有偏移，建议调整元素位置使其更居中")
            else:
                score = 60
                issues.append("版面严重失衡，建议重新调整元素布局")

        # 非对称平衡：允许偏移但应有意图
        else:
            # 非对称布局更灵活，只要不是极端偏移即可
            if offset_x < 0.6 and offset_y < 0.6:
                score = 100
            else:
                score = 75
                issues.append("版面过于偏向一侧，建议调整平衡")

        return score, issues

    def _check_whitespace(
        self,
        image: Image.Image,
        text_items: List[Dict],
        expected_whitespace: str
    ) -> Tuple[float, List[str]]:
        """检查留白"""
        if not text_items:
            return 100, []

        issues = []
        img_width, img_height = image.size
        img_area = img_width * img_height

        # 计算文字占用的总面积
        text_area = sum(item['size']['area'] for item in text_items)

        # 计算留白比例
        whitespace_ratio = 1 - (text_area / img_area)

        # 根据期望的留白判断
        if expected_whitespace == 'minimal':
            if whitespace_ratio < 0.4:
                score = 100
            elif whitespace_ratio < 0.6:
                score = 85
                issues.append("留白略多，品牌风格建议更紧凑的布局")
            else:
                score = 70
                issues.append("留白过多，建议增加内容密度")

        elif expected_whitespace == 'generous':
            if whitespace_ratio > 0.7:
                score = 100
            elif whitespace_ratio > 0.5:
                score = 85
                issues.append("留白略少，品牌风格建议更多留白")
            else:
                score = 70
                issues.append("内容过于密集，建议增加留白")

        else:  # moderate
            if 0.5 <= whitespace_ratio <= 0.7:
                score = 100
            elif 0.4 <= whitespace_ratio <= 0.8:
                score = 85
            else:
                score = 70
                if whitespace_ratio < 0.4:
                    issues.append("内容过于密集，建议适当增加留白")
                else:
                    issues.append("留白过多，建议增加内容或调整布局")

        return score, issues

    def _generate_suggestions(
        self,
        alignment_score: float,
        spacing_score: float,
        hierarchy_score: float,
        balance_score: float,
        whitespace_score: float,
        layout_rules: Dict
    ) -> List[str]:
        """生成排版优化建议"""
        suggestions = []

        if alignment_score < 80:
            suggestions.append(
                f"建议统一文字对齐方式为 {layout_rules.get('alignment', 'left')} 对齐"
            )

        if spacing_score < 80:
            suggestions.append("建议保持一致的行间距，提升阅读体验")

        if hierarchy_score < 80:
            suggestions.append("建议建立清晰的文字层级：标题、正文、注释")

        if balance_score < 75:
            if layout_rules.get('balance') == 'symmetric':
                suggestions.append("建议调整元素布局，使视觉重心更居中")
            else:
                suggestions.append("建议优化元素分布，避免过度偏向一侧")

        if whitespace_score < 75:
            whitespace_type = layout_rules.get('whitespace', 'moderate')
            if whitespace_type == 'generous':
                suggestions.append("建议增加留白，打造简洁大气的视觉效果")
            elif whitespace_type == 'minimal':
                suggestions.append("建议紧凑布局，提高内容密度")
            else:
                suggestions.append("建议适度调整留白，达到最佳视觉平衡")

        return suggestions


def create_layout_detector() -> LayoutDetector:
    """创建排版检测器的工厂函数"""
    return LayoutDetector()
