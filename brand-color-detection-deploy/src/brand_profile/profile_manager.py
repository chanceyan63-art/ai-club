"""
品牌档案管理器
负责品牌档案的创建、读取、更新和删除
"""

import os
import json
from typing import List, Optional, Dict
from pathlib import Path
from src.brand_profile.schema import BrandProfile, BrandColor, BrandFont, BrandTextStyle, BrandStyleFeatures


class BrandProfileManager:
    """品牌档案管理器"""

    def __init__(self, storage_dir: str = "data/brand_profiles"):
        """
        初始化品牌档案管理器

        Args:
            storage_dir: 品牌档案存储目录
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def save(self, profile: BrandProfile) -> bool:
        """
        保存品牌档案

        Args:
            profile: 品牌档案对象

        Returns:
            是否保存成功
        """
        try:
            # 验证档案
            is_valid, message = profile.validate()
            if not is_valid:
                print(f"品牌档案验证失败: {message}")
                return False

            # 保存为 JSON 文件
            file_path = self.storage_dir / f"{profile.brand_id}.json"
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(profile.to_json())

            print(f"品牌档案已保存: {file_path}")
            return True

        except Exception as e:
            print(f"保存品牌档案失败: {e}")
            return False

    def load(self, brand_id: str) -> Optional[BrandProfile]:
        """
        加载品牌档案

        Args:
            brand_id: 品牌 ID

        Returns:
            品牌档案对象，如果不存在则返回 None
        """
        try:
            file_path = self.storage_dir / f"{brand_id}.json"

            if not file_path.exists():
                print(f"品牌档案不存在: {brand_id}")
                return None

            with open(file_path, 'r', encoding='utf-8') as f:
                json_str = f.read()

            profile = BrandProfile.from_json(json_str)
            return profile

        except Exception as e:
            print(f"加载品牌档案失败: {e}")
            return None

    def load_by_name(self, brand_name: str) -> Optional[BrandProfile]:
        """
        根据品牌名称加载档案

        Args:
            brand_name: 品牌名称

        Returns:
            品牌档案对象，如果不存在则返回 None
        """
        all_profiles = self.list_all()

        for profile in all_profiles:
            if profile.brand_name == brand_name:
                return profile

        return None

    def delete(self, brand_id: str) -> bool:
        """
        删除品牌档案

        Args:
            brand_id: 品牌 ID

        Returns:
            是否删除成功
        """
        try:
            file_path = self.storage_dir / f"{brand_id}.json"

            if not file_path.exists():
                print(f"品牌档案不存在: {brand_id}")
                return False

            file_path.unlink()
            print(f"品牌档案已删除: {brand_id}")
            return True

        except Exception as e:
            print(f"删除品牌档案失败: {e}")
            return False

    def list_all(self) -> List[BrandProfile]:
        """
        列出所有品牌档案

        Returns:
            品牌档案列表
        """
        profiles = []

        try:
            for file_path in self.storage_dir.glob("*.json"):
                with open(file_path, 'r', encoding='utf-8') as f:
                    json_str = f.read()
                    profile = BrandProfile.from_json(json_str)
                    profiles.append(profile)

        except Exception as e:
            print(f"列出品牌档案失败: {e}")

        return profiles

    def list_names(self) -> List[str]:
        """
        列出所有品牌名称

        Returns:
            品牌名称列表
        """
        profiles = self.list_all()
        return [p.brand_name for p in profiles]

    def exists(self, brand_id: str) -> bool:
        """
        检查品牌档案是否存在

        Args:
            brand_id: 品牌 ID

        Returns:
            是否存在
        """
        file_path = self.storage_dir / f"{brand_id}.json"
        return file_path.exists()

    def update(self, profile: BrandProfile) -> bool:
        """
        更新品牌档案

        Args:
            profile: 品牌档案对象

        Returns:
            是否更新成功
        """
        if not self.exists(profile.brand_id):
            print(f"品牌档案不存在: {profile.brand_id}")
            return False

        profile.update_timestamp()
        return self.save(profile)

    def create_from_colors(self,
                          brand_name: str,
                          colors: List[Dict],
                          visual_keywords: List[str] = None,
                          description: str = "") -> BrandProfile:
        """
        从颜色列表创建品牌档案

        Args:
            brand_name: 品牌名称
            colors: 颜色列表
            visual_keywords: 视觉关键词
            description: 品牌描述

        Returns:
            品牌档案对象
        """
        import uuid

        brand_id = str(uuid.uuid4())[:8]

        # 转换颜色格式
        brand_colors = []
        for color in colors:
            brand_colors.append(BrandColor(
                rgb=color['rgb'],
                hex=color['hex'],
                lab=color['lab'],
                ratio=color.get('ratio', 0),
                name=color.get('name', '颜色')
            ))

        # 创建风格特征
        style_features = BrandStyleFeatures(
            visual_style="现代科技",
            style_keywords=visual_keywords or []
        )

        # 创建品牌档案
        profile = BrandProfile(
            brand_id=brand_id,
            brand_name=brand_name,
            colors=brand_colors,
            visual_keywords=visual_keywords or [],
            style_features=style_features,
            description=description
        )

        return profile

    def get_summary(self) -> Dict:
        """
        获取品牌库摘要信息

        Returns:
            摘要字典
        """
        profiles = self.list_all()

        return {
            'total_brands': len(profiles),
            'brand_names': [p.brand_name for p in profiles],
            'storage_dir': str(self.storage_dir)
        }
