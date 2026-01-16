"""
文本处理工具函数模块
提供文本提取、分词、关键词匹配等功能
"""

import re
from typing import List, Dict, Tuple
import jieba


def extract_keywords(text: str, top_n: int = 10) -> List[str]:
    """
    从文本中提取关键词（中文）

    Args:
        text: 输入文本
        top_n: 返回的关键词数量

    Returns:
        关键词列表
    """
    # 中文分词
    words = jieba.cut(text)

    # 过滤停用词和标点
    stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都',
                  '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你',
                  '会', '着', '没有', '看', '好', '自己', '这'}

    filtered_words = [w for w in words if w not in stop_words and len(w) > 1]

    # 统计词频
    word_freq = {}
    for word in filtered_words:
        word_freq[word] = word_freq.get(word, 0) + 1

    # 按频率排序
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)

    return [word for word, freq in sorted_words[:top_n]]


def calculate_keyword_match_score(text: str,
                                  required_keywords: List[str],
                                  avoid_keywords: List[str] = None) -> Dict:
    """
    计算文本与品牌关键词的匹配度

    Args:
        text: 待检测文本
        required_keywords: 品牌推荐关键词
        avoid_keywords: 品牌禁用关键词

    Returns:
        匹配结果字典
    """
    if avoid_keywords is None:
        avoid_keywords = []

    text_lower = text.lower()

    # 检测推荐关键词
    matched_keywords = []
    for keyword in required_keywords:
        if keyword.lower() in text_lower:
            matched_keywords.append(keyword)

    # 检测禁用关键词
    found_avoid_keywords = []
    for keyword in avoid_keywords:
        if keyword.lower() in text_lower:
            found_avoid_keywords.append(keyword)

    # 计算匹配分数
    if len(required_keywords) > 0:
        match_ratio = len(matched_keywords) / len(required_keywords)
    else:
        match_ratio = 0

    # 惩罚禁用关键词
    penalty = len(found_avoid_keywords) * 0.2

    score = max(0, min(100, match_ratio * 100 - penalty * 100))

    return {
        'score': score,
        'matched_keywords': matched_keywords,
        'avoid_keywords_found': found_avoid_keywords,
        'match_ratio': match_ratio
    }


def analyze_text_tone(text: str) -> str:
    """
    简单的文本语气分析（基于规则）

    Args:
        text: 输入文本

    Returns:
        语气描述
    """
    # 专业词汇
    professional_words = ['创新', '技术', '解决方案', '优化', '高效', '专业',
                         '智能', '科技', '研发', '服务']

    # 随意词汇
    casual_words = ['呀', '哦', '啦', '哈', '嘿', '哇', '超级', '非常',
                   '特别', '很棒']

    # 营销词汇
    marketing_words = ['限时', '优惠', '折扣', '特价', '促销', '抢购',
                      '秒杀', '福利', '免费', '赠送']

    text_lower = text.lower()

    professional_count = sum(1 for w in professional_words if w in text_lower)
    casual_count = sum(1 for w in casual_words if w in text_lower)
    marketing_count = sum(1 for w in marketing_words if w in text_lower)

    if professional_count > casual_count and professional_count > marketing_count:
        return "专业、正式"
    elif casual_count > professional_count:
        return "轻松、随意"
    elif marketing_count > 0:
        return "营销、促销"
    else:
        return "中性、平和"


def calculate_text_similarity(text1: str, text2: str) -> float:
    """
    计算两个文本的相似度（简化版：基于共同词汇）

    Args:
        text1: 第一个文本
        text2: 第二个文本

    Returns:
        相似度分数 (0-1)
    """
    # 分词
    words1 = set(jieba.cut(text1))
    words2 = set(jieba.cut(text2))

    # 过滤停用词
    stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不'}
    words1 = words1 - stop_words
    words2 = words2 - stop_words

    if not words1 or not words2:
        return 0.0

    # Jaccard 相似度
    intersection = words1 & words2
    union = words1 | words2

    similarity = len(intersection) / len(union) if union else 0.0

    return similarity


def clean_text(text: str) -> str:
    """
    清理文本（去除特殊字符、多余空格等）

    Args:
        text: 输入文本

    Returns:
        清理后的文本
    """
    # 去除特殊字符（保留中英文、数字、常用标点）
    text = re.sub(r'[^\w\s\u4e00-\u9fff,.!?;:，。！？；：、]', '', text)

    # 去除多余空格
    text = ' '.join(text.split())

    return text.strip()


def extract_sentences(text: str) -> List[str]:
    """
    将文本分割成句子

    Args:
        text: 输入文本

    Returns:
        句子列表
    """
    # 中英文句子分隔符
    separators = r'[。！？.!?;；]'

    sentences = re.split(separators, text)

    # 清理并过滤空句子
    sentences = [s.strip() for s in sentences if s.strip()]

    return sentences


def calculate_text_length_score(text: str,
                                ideal_min: int = 10,
                                ideal_max: int = 100) -> float:
    """
    根据文本长度评分

    Args:
        text: 输入文本
        ideal_min: 理想最小长度
        ideal_max: 理想最大长度

    Returns:
        长度评分 (0-100)
    """
    length = len(text)

    if ideal_min <= length <= ideal_max:
        return 100.0
    elif length < ideal_min:
        return (length / ideal_min) * 100
    else:
        # 超过理想长度，逐渐降分
        excess = length - ideal_max
        penalty = min(excess / ideal_max, 0.5)  # 最多扣50分
        return 100 * (1 - penalty)


def detect_language(text: str) -> str:
    """
    检测文本的主要语言

    Args:
        text: 输入文本

    Returns:
        语言标识 ("zh", "en", "mixed")
    """
    # 统计中文字符
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))

    # 统计英文字符
    english_chars = len(re.findall(r'[a-zA-Z]', text))

    total_chars = chinese_chars + english_chars

    if total_chars == 0:
        return "unknown"

    chinese_ratio = chinese_chars / total_chars

    if chinese_ratio > 0.7:
        return "zh"
    elif chinese_ratio < 0.3:
        return "en"
    else:
        return "mixed"


def format_text_for_display(text: str, max_length: int = 100) -> str:
    """
    格式化文本用于显示（截断过长文本）

    Args:
        text: 输入文本
        max_length: 最大长度

    Returns:
        格式化后的文本
    """
    text = clean_text(text)

    if len(text) <= max_length:
        return text

    return text[:max_length] + "..."
