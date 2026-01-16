/**
 * 品牌色彩检测 - 颜色工具函数
 */

// 品牌配置数据
const BRAND_DATA = {
    anker: {
        name: 'Anker',
        description: '科技感、可靠、创新',
        primaryColors: ['#00A3E0', '#0066CC'],
        secondaryColors: ['#F0F0F0', '#FFFFFF', '#333333'],
        keywords: ['科技', '创新', '可靠', '充电', '智能']
    },
    eufy: {
        name: 'Eufy',
        description: '智能家居、简约、舒适',
        primaryColors: ['#4A90E2', '#7ED321'],
        secondaryColors: ['#F5F5F5', '#FFFFFF', '#666666'],
        keywords: ['智能', '家居', '安全', '简约', '舒适']
    },
    soundcore: {
        name: 'Soundcore',
        description: '音乐、活力、年轻',
        primaryColors: ['#FF6B6B', '#4ECDC4'],
        secondaryColors: ['#FFE66D', '#FFFFFF', '#2C3E50'],
        keywords: ['音乐', '声音', '活力', '年轻', '自由']
    }
};

/**
 * 将 HEX 颜色转换为 RGB
 * @param {string} hex - HEX 颜色值
 * @returns {object} RGB 对象 {r, g, b}
 */
function hexToRgb(hex) {
    hex = hex.replace('#', '');
    return {
        r: parseInt(hex.substr(0, 2), 16),
        g: parseInt(hex.substr(2, 2), 16),
        b: parseInt(hex.substr(4, 2), 16)
    };
}

/**
 * 将 RGB 颜色转换为 HEX
 * @param {number} r - 红色值 (0-255)
 * @param {number} g - 绿色值 (0-255)
 * @param {number} b - 蓝色值 (0-255)
 * @returns {string} HEX 颜色值
 */
function rgbToHex(r, g, b) {
    return '#' + [r, g, b].map(x => {
        const hex = Math.round(x).toString(16);
        return hex.length === 1 ? '0' + hex : hex;
    }).join('');
}

/**
 * 计算两个颜色之间的欧氏距离（简化版 ΔE）
 * @param {object} color1 - 第一个颜色 {r, g, b}
 * @param {object} color2 - 第二个颜色 {r, g, b}
 * @returns {number} 颜色差异值
 */
function calculateColorDistance(color1, color2) {
    const rDiff = color1.r - color2.r;
    const gDiff = color1.g - color2.g;
    const bDiff = color1.b - color2.b;
    return Math.sqrt(rDiff * rDiff + gDiff * gDiff + bDiff * bDiff);
}

/**
 * 从图片中提取主要颜色
 * @param {HTMLImageElement} img - 图片元素
 * @param {number} colorCount - 要提取的颜色数量
 * @returns {Array} 颜色数组
 */
function extractColorsFromImage(img, colorCount = 5) {
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');

    // 缩小图片以提高处理速度
    const maxSize = 200;
    let width = img.width;
    let height = img.height;

    if (width > height && width > maxSize) {
        height = (height / width) * maxSize;
        width = maxSize;
    } else if (height > maxSize) {
        width = (width / height) * maxSize;
        height = maxSize;
    }

    canvas.width = width;
    canvas.height = height;
    ctx.drawImage(img, 0, 0, width, height);

    // 获取图片像素数据
    const imageData = ctx.getImageData(0, 0, width, height);
    const pixels = imageData.data;

    // 使用简化的 K-Means 算法提取颜色
    const colors = kMeansClustering(pixels, colorCount);

    return colors;
}

/**
 * 简化的 K-Means 聚类算法
 * @param {Uint8ClampedArray} pixels - 像素数据
 * @param {number} k - 聚类数量
 * @returns {Array} 聚类中心（颜色）
 */
function kMeansClustering(pixels, k) {
    const colors = [];
    const step = 10; // 采样步长，提高处理速度

    // 采样像素
    for (let i = 0; i < pixels.length; i += 4 * step) {
        const r = pixels[i];
        const g = pixels[i + 1];
        const b = pixels[i + 2];
        const a = pixels[i + 3];

        // 跳过透明像素和过暗/过亮的像素
        if (a < 128 || (r + g + b < 50) || (r + g + b > 720)) {
            continue;
        }

        colors.push({ r, g, b, count: 1 });
    }

    if (colors.length === 0) {
        return [];
    }

    // 简化版聚类：按颜色相似度合并
    const clusters = [];
    const threshold = 50; // 颜色差异阈值

    for (const color of colors) {
        let found = false;
        for (const cluster of clusters) {
            if (calculateColorDistance(color, cluster) < threshold) {
                // 合并到现有聚类
                cluster.r = (cluster.r * cluster.count + color.r) / (cluster.count + 1);
                cluster.g = (cluster.g * cluster.count + color.g) / (cluster.count + 1);
                cluster.b = (cluster.b * cluster.count + color.b) / (cluster.count + 1);
                cluster.count++;
                found = true;
                break;
            }
        }

        if (!found) {
            clusters.push({ ...color });
        }
    }

    // 按出现次数排序并取前 k 个
    clusters.sort((a, b) => b.count - a.count);
    return clusters.slice(0, k).map((c, index) => ({
        hex: rgbToHex(c.r, c.g, c.b),
        rgb: { r: Math.round(c.r), g: Math.round(c.g), b: Math.round(c.b) },
        percentage: c.count,
        rank: index + 1
    }));
}

/**
 * 匹配图片颜色与品牌颜色
 * @param {Array} extractedColors - 提取的颜色数组
 * @param {Array} brandColors - 品牌颜色数组
 * @returns {object} 匹配结果
 */
function matchBrandColors(extractedColors, brandColors) {
    const matches = [];
    const threshold = 80; // 匹配阈值

    for (const extracted of extractedColors) {
        for (const brandHex of brandColors) {
            const brandRgb = hexToRgb(brandHex);
            const distance = calculateColorDistance(extracted.rgb, brandRgb);

            if (distance < threshold) {
                matches.push({
                    extractedColor: extracted.hex,
                    brandColor: brandHex,
                    distance: distance,
                    similarity: Math.max(0, 100 - distance / 2)
                });
            }
        }
    }

    return {
        matches: matches,
        matchCount: matches.length,
        hasGoodMatch: matches.some(m => m.similarity > 70)
    };
}

/**
 * 计算综合评分
 * @param {object} matchResult - 匹配结果
 * @param {Array} extractedColors - 提取的颜色
 * @param {object} brandData - 品牌数据
 * @returns {object} 评分结果
 */
function calculateScore(matchResult, extractedColors, brandData) {
    let score = 0;
    const details = [];

    // 1. 颜色匹配度评分 (0-50分)
    const colorScore = Math.min(50, matchResult.matchCount * 15 +
        (matchResult.hasGoodMatch ? 20 : 0));
    score += colorScore;
    details.push(`颜色匹配：${colorScore}/50分`);

    // 2. 主色调使用评分 (0-30分)
    const primaryMatches = matchResult.matches.filter(m =>
        brandData.primaryColors.includes(m.brandColor.toUpperCase())
    );
    const primaryScore = Math.min(30, primaryMatches.length * 15);
    score += primaryScore;
    details.push(`主色调使用：${primaryScore}/30分`);

    // 3. 颜色数量适中性 (0-20分)
    const countScore = extractedColors.length >= 3 && extractedColors.length <= 6 ? 20 : 10;
    score += countScore;
    details.push(`颜色数量：${countScore}/20分`);

    return {
        score: Math.round(score),
        details: details,
        level: score >= 80 ? 'excellent' : score >= 60 ? 'good' : score >= 40 ? 'fair' : 'poor'
    };
}

/**
 * 生成改进建议
 * @param {object} scoreResult - 评分结果
 * @param {object} matchResult - 匹配结果
 * @param {object} brandData - 品牌数据
 * @returns {Array} 建议列表
 */
function generateSuggestions(scoreResult, matchResult, brandData) {
    const suggestions = [];

    if (scoreResult.score < 60) {
        suggestions.push(`建议增加 ${brandData.name} 品牌主色的使用`);
    }

    if (!matchResult.hasGoodMatch) {
        suggestions.push(`建议使用品牌标准色：${brandData.primaryColors.join('、')}`);
    }

    if (matchResult.matchCount === 0) {
        suggestions.push('图片颜色与品牌色差异较大，建议调整配色方案');
    }

    suggestions.push('保持设计风格与品牌调性一致');
    suggestions.push('注意颜色对比度，确保视觉效果清晰');

    return suggestions;
}
