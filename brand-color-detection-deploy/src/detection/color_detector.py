"""
颜色检测引擎
基于 ΔE2000 和色彩占比分析物料是否符合品牌规范
"""

import numpy as np
from typing import Dict, List, Tuple
from src.utils.color_utils import calculate_delta_e, evaluate_color_match, find_closest_brand_color
from src.utils.image_utils import load_image, extract_dominant_colors
from src.brand_profile.schema import BrandProfile


class ColorDetector:
    """颜色检测器"""

    def __init__(self, brand_profile: BrandProfile, delta_e_threshold: float = 10.0):
        """
        初始化颜色检测器

        Args:
            brand_profile: 品牌档案
            delta_e_threshold: ΔE 阈值，小于此值认为是同一颜色
        """
        self.brand_profile = brand_profile
        self.delta_e_threshold = delta_e_threshold

        # 按类别分组品牌颜色
        self.colors_by_category = self._group_colors_by_category()

    def _group_colors_by_category(self) -> Dict[str, List[Dict]]:
        """按类别分组品牌颜色"""
        groups = {}

        for color in self.brand_profile.colors:
            category = color.__dict__.get('category', '未分类')

            if category not in groups:
                groups[category] = []

            groups[category].append({
                'rgb': tuple(color.rgb),
                'hex': color.hex,
                'lab': tuple(color.lab),
                'name': color.name,
                'ratio': color.ratio
            })

        return groups

    def detect(self, image_path_or_bytes) -> Dict:
        """
        检测物料颜色是否符合品牌规范

        Args:
            image_path_or_bytes: 图像路径或字节数据

        Returns:
            检测结果字典
        """
        # 加载图像
        image = load_image(image_path_or_bytes)

        # 提取物料中的主要颜色
        material_colors = extract_dominant_colors(image, num_colors=8, min_ratio=0.03)

        # 对每个物料颜色进行分类和匹配
        color_analysis = []
        category_ratios = {}

        for material_rgb, material_ratio in material_colors:
            # 找到最接近的品牌颜色
            closest = self._find_closest_brand_color(material_rgb)

            if closest:
                delta_e = closest['delta_e']
                brand_color = closest['brand_color']
                category = brand_color.get('category', '未分类')

                # 累计各类别的占比
                category_ratios[category] = category_ratios.get(category, 0) + material_ratio

                # 评估匹配度
                match_eval = evaluate_color_match(delta_e)

                color_analysis.append({
                    'material_color': {
                        'rgb': list(material_rgb),
                        'ratio': material_ratio
                    },
                    'matched_brand_color': brand_color,
                    'delta_e': delta_e,
                    'category': category,
                    'match_evaluation': match_eval
                })
            else:
                # 未找到匹配的品牌颜色
                color_analysis.append({
                    'material_color': {
                        'rgb': list(material_rgb),
                        'ratio': material_ratio
                    },
                    'matched_brand_color': None,
                    'delta_e': None,
                    'category': '非品牌色',
                    'match_evaluation': {
                        'score': 0,
                        'level': '不匹配',
                        'description': '未在品牌色盘中找到相近颜色'
                    }
                })

        # 评估类别占比是否符合规范
        ratio_compliance = self._evaluate_ratio_compliance(category_ratios)

        # 计算总体颜色分数
        overall_score = self._calculate_overall_score(color_analysis, ratio_compliance)

        return {
            'overall_score': overall_score,
            'color_analysis': color_analysis,
            'category_ratios': category_ratios,
            'ratio_compliance': ratio_compliance,
            'brand_name': self.brand_profile.brand_name,
            'total_material_colors': len(material_colors)
        }

    def _find_closest_brand_color(self, material_rgb: Tuple[int, int, int]) -> Dict:
        """
        找到最接近的品牌颜色

        Args:
            material_rgb: 物料颜色 RGB

        Returns:
            匹配结果字典
        """
        min_delta_e = float('inf')
        closest = None

        # 遍历所有品牌颜色
        for color in self.brand_profile.colors:
            brand_rgb = tuple(color.rgb)
            delta_e = calculate_delta_e(material_rgb, brand_rgb)

            if delta_e < min_delta_e:
                min_delta_e = delta_e
                closest = {
                    'brand_color': {
                        'rgb': list(color.rgb),
                        'hex': color.hex,
                        'name': color.name,
                        'category': getattr(color, 'category', '未分类')
                    },
                    'delta_e': delta_e
                }

        # 如果最小 ΔE 大于阈值的2倍，认为没有匹配
        if min_delta_e > self.delta_e_threshold * 2:
            return None

        return closest

    def _evaluate_ratio_compliance(self, actual_ratios: Dict[str, float]) -> Dict:
        """
        评估类别占比是否符合规范

        Args:
            actual_ratios: 实际各类别占比

        Returns:
            符合度评估结果
        """
        # 获取品牌档案中的色彩规则
        color_rules = getattr(self.brand_profile, 'color_rules', None)

        if not color_rules:
            # 没有定义规则，返回基础评估
            return {
                'has_rules': False,
                'compliance': []
            }

        compliance_results = []

        for category, rules in color_rules.items():
            actual_ratio = actual_ratios.get(category, 0.0)

            # 获取目标值和容差
            target_ratio = rules.get('target_ratio')
            tolerance = rules.get('tolerance')
            min_ratio = rules.get('min_ratio')
            max_ratio = rules.get('max_ratio')

            # 计算允许范围
            if target_ratio is not None and tolerance is not None:
                allowed_min = target_ratio - tolerance
                allowed_max = target_ratio + tolerance
            elif min_ratio is not None and max_ratio is not None:
                allowed_min = min_ratio
                allowed_max = max_ratio
            else:
                # 规则定义不完整
                continue

            # 判断是否符合
            is_compliant = allowed_min <= actual_ratio <= allowed_max

            # 计算偏差程度
            if actual_ratio < allowed_min:
                deviation = allowed_min - actual_ratio
                deviation_direction = "偏低"
            elif actual_ratio > allowed_max:
                deviation = actual_ratio - allowed_max
                deviation_direction = "偏高"
            else:
                deviation = 0
                deviation_direction = "符合"

            # 计算符合度分数（0-100）
            if is_compliant:
                compliance_score = 100
            else:
                # 根据偏差程度扣分
                penalty = min(abs(deviation) * 200, 100)  # 偏差每 0.5 扣 100 分
                compliance_score = max(0, 100 - penalty)

            compliance_results.append({
                'category': category,
                'target_ratio': target_ratio,
                'actual_ratio': actual_ratio,
                'allowed_range': (allowed_min, allowed_max),
                'is_compliant': is_compliant,
                'deviation': deviation,
                'deviation_direction': deviation_direction,
                'compliance_score': compliance_score,
                'description': rules.get('description', '')
            })

        return {
            'has_rules': True,
            'compliance': compliance_results
        }

    def _calculate_overall_score(self,
                                 color_analysis: List[Dict],
                                 ratio_compliance: Dict) -> float:
        """
        计算总体颜色分数

        Args:
            color_analysis: 颜色分析结果
            ratio_compliance: 占比符合度结果

        Returns:
            总体分数 (0-100)
        """
        if not color_analysis:
            return 0.0

        # 1. 计算颜色匹配度分数（权重 60%）
        color_match_scores = []
        for analysis in color_analysis:
            match_eval = analysis['match_evaluation']
            score = match_eval['score']
            ratio = analysis['material_color']['ratio']

            # 按占比加权
            color_match_scores.append(score * ratio)

        avg_color_match_score = sum(color_match_scores)

        # 2. 计算占比符合度分数（权重 40%）
        if ratio_compliance.get('has_rules'):
            compliance_scores = [c['compliance_score'] for c in ratio_compliance['compliance']]
            avg_compliance_score = np.mean(compliance_scores) if compliance_scores else 100
        else:
            # 没有规则，给满分
            avg_compliance_score = 100

        # 3. 综合分数
        overall_score = avg_color_match_score * 0.6 + avg_compliance_score * 0.4

        return round(overall_score, 1)

    def generate_color_report(self, detection_result: Dict) -> str:
        """
        生成颜色检测文本报告

        Args:
            detection_result: 检测结果

        Returns:
            文本报告
        """
        report = []
        report.append("="*70)
        report.append(f"颜色检测报告 - {detection_result['brand_name']}")
        report.append("="*70)
        report.append("")

        # 总体评分
        score = detection_result['overall_score']
        report.append(f"总体评分: {score:.1f}/100")

        if score >= 90:
            level = "优秀 ✅"
        elif score >= 75:
            level = "良好 👍"
        elif score >= 60:
            level = "中等 ⚠️"
        else:
            level = "不合格 ❌"

        report.append(f"评级: {level}")
        report.append("")

        # 类别占比分析
        report.append("-"*70)
        report.append("色彩占比分析")
        report.append("-"*70)

        category_ratios = detection_result['category_ratios']
        for category, ratio in sorted(category_ratios.items(), key=lambda x: x[1], reverse=True):
            report.append(f"{category}: {ratio*100:.1f}%")

        report.append("")

        # 占比符合度
        ratio_compliance = detection_result['ratio_compliance']
        if ratio_compliance.get('has_rules'):
            report.append("-"*70)
            report.append("占比规范符合度")
            report.append("-"*70)

            for compliance in ratio_compliance['compliance']:
                category = compliance['category']
                actual = compliance['actual_ratio'] * 100
                target = compliance.get('target_ratio', 0) * 100
                allowed_min, allowed_max = compliance['allowed_range']
                is_compliant = compliance['is_compliant']

                status = "✅ 符合" if is_compliant else f"❌ {compliance['deviation_direction']}"

                report.append(f"{category}:")
                report.append(f"  实际占比: {actual:.1f}%")
                report.append(f"  目标占比: {target:.1f}%")
                report.append(f"  允许范围: {allowed_min*100:.1f}% - {allowed_max*100:.1f}%")
                report.append(f"  状态: {status}")
                report.append("")

        # 颜色匹配详情
        report.append("-"*70)
        report.append("颜色匹配详情")
        report.append("-"*70)

        for i, analysis in enumerate(detection_result['color_analysis'][:5], 1):  # 只显示前5个
            material_color = analysis['material_color']
            matched = analysis['matched_brand_color']
            delta_e = analysis['delta_e']
            match_eval = analysis['match_evaluation']

            report.append(f"\n颜色 {i}: (占比 {material_color['ratio']*100:.1f}%)")

            if matched:
                report.append(f"  匹配到: {matched['name']} ({matched['hex']})")
                report.append(f"  ΔE2000: {delta_e:.2f}")
                report.append(f"  匹配度: {match_eval['level']} ({match_eval['score']}/100)")
            else:
                report.append(f"  状态: 未找到匹配的品牌颜色")

        report.append("")
        report.append("="*70)

        return "\n".join(report)
