/**
 * 品牌色彩检测 - 主应用逻辑
 */

// 全局变量
let currentBrand = null;
let currentImage = null;
let extractedColors = [];

// DOM 元素
const brandSelect = document.getElementById('brandSelect');
const brandInfo = document.getElementById('brandInfo');
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const imagePreview = document.getElementById('imagePreview');
const resultSection = document.getElementById('resultSection');
const loadingOverlay = document.getElementById('loadingOverlay');

// ====== 初始化 ======
document.addEventListener('DOMContentLoaded', function() {
    initEventListeners();
});

/**
 * 初始化事件监听器
 */
function initEventListeners() {
    // 品牌选择
    brandSelect.addEventListener('change', handleBrandChange);

    // 文件上传
    fileInput.addEventListener('change', handleFileSelect);

    // 拖拽上传
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);

    // 点击上传区域触发文件选择
    uploadArea.addEventListener('click', function() {
        fileInput.click();
    });
}

/**
 * 处理品牌选择
 */
function handleBrandChange(event) {
    const brandId = event.target.value;

    if (!brandId) {
        brandInfo.classList.add('hidden');
        currentBrand = null;
        return;
    }

    currentBrand = BRAND_DATA[brandId];
    displayBrandInfo(currentBrand);
    brandInfo.classList.remove('hidden');

    // 如果已经上传了图片，重新分析
    if (currentImage) {
        analyzeImage();
    }
}

/**
 * 显示品牌信息
 */
function displayBrandInfo(brand) {
    const allColors = [...brand.primaryColors, ...brand.secondaryColors];

    brandInfo.innerHTML = `
        <h3>${brand.name}</h3>
        <p>${brand.description}</p>
        <div class="brand-colors">
            ${allColors.map((color, index) => `
                <div class="brand-color"
                     style="background-color: ${color}"
                     data-color="${color}"
                     title="${index < brand.primaryColors.length ? '主色' : '辅助色'}">
                </div>
            `).join('')}
        </div>
    `;
}

/**
 * 处理文件选择
 */
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        processImageFile(file);
    }
}

/**
 * 处理拖拽悬停
 */
function handleDragOver(event) {
    event.preventDefault();
    event.stopPropagation();
    uploadArea.classList.add('dragover');
}

/**
 * 处理拖拽离开
 */
function handleDragLeave(event) {
    event.preventDefault();
    event.stopPropagation();
    uploadArea.classList.remove('dragover');
}

/**
 * 处理拖拽放下
 */
function handleDrop(event) {
    event.preventDefault();
    event.stopPropagation();
    uploadArea.classList.remove('dragover');

    const files = event.dataTransfer.files;
    if (files.length > 0) {
        processImageFile(files[0]);
    }
}

/**
 * 处理图片文件
 */
function processImageFile(file) {
    // 验证文件类型
    if (!file.type.match(/image\/(jpeg|jpg|png)/)) {
        alert('请上传 JPG 或 PNG 格式的图片');
        return;
    }

    // 验证文件大小（最大 10MB）
    if (file.size > 10 * 1024 * 1024) {
        alert('图片大小不能超过 10MB');
        return;
    }

    // 显示加载动画
    showLoading();

    // 读取图片
    const reader = new FileReader();
    reader.onload = function(e) {
        const img = new Image();
        img.onload = function() {
            currentImage = img;
            displayImagePreview(e.target.result);
            analyzeImage();
        };
        img.onerror = function() {
            alert('图片加载失败，请重试');
            hideLoading();
        };
        img.src = e.target.result;
    };
    reader.onerror = function() {
        alert('文件读取失败，请重试');
        hideLoading();
    };
    reader.readAsDataURL(file);
}

/**
 * 显示图片预览
 */
function displayImagePreview(dataUrl) {
    imagePreview.innerHTML = `
        <img src="${dataUrl}" alt="上传的图片">
    `;
    imagePreview.classList.remove('hidden');
}

/**
 * 分析图片
 */
function analyzeImage() {
    if (!currentImage) {
        return;
    }

    if (!currentBrand) {
        alert('请先选择品牌');
        hideLoading();
        return;
    }

    showLoading();

    // 模拟异步处理
    setTimeout(() => {
        try {
            // 1. 提取颜色
            extractedColors = extractColorsFromImage(currentImage, 5);

            // 2. 匹配品牌颜色
            const allBrandColors = [
                ...currentBrand.primaryColors,
                ...currentBrand.secondaryColors
            ];
            const matchResult = matchBrandColors(extractedColors, allBrandColors);

            // 3. 计算评分
            const scoreResult = calculateScore(matchResult, extractedColors, currentBrand);

            // 4. 生成建议
            const suggestions = generateSuggestions(scoreResult, matchResult, currentBrand);

            // 5. 显示结果
            displayResults(extractedColors, matchResult, scoreResult, suggestions);

            hideLoading();
        } catch (error) {
            console.error('分析失败:', error);
            alert('图片分析失败，请重试');
            hideLoading();
        }
    }, 500);
}

/**
 * 显示分析结果
 */
function displayResults(colors, matchResult, scoreResult, suggestions) {
    // 显示综合评分
    document.getElementById('totalScore').textContent = scoreResult.score;
    document.getElementById('scoreProgress').style.width = scoreResult.score + '%';

    // 根据评分设置进度条颜色
    const progressBar = document.getElementById('scoreProgress');
    if (scoreResult.score >= 80) {
        progressBar.style.background = '#28a745';
    } else if (scoreResult.score >= 60) {
        progressBar.style.background = '#ffc107';
    } else {
        progressBar.style.background = '#dc3545';
    }

    // 显示提取的颜色
    const colorsHtml = colors.map(color => `
        <div class="color-item">
            <div class="color-box" style="background-color: ${color.hex}"></div>
            <div class="color-hex">${color.hex}</div>
            <div class="color-percentage">第 ${color.rank} 主色</div>
        </div>
    `).join('');
    document.getElementById('colorsResult').innerHTML = colorsHtml;

    // 显示匹配结果
    let matchHtml = '';
    let matchClass = '';

    if (matchResult.matchCount === 0) {
        matchHtml = `
            <h4>⚠️ 未找到匹配的品牌颜色</h4>
            <p>图片中的颜色与 ${currentBrand.name} 品牌标准色差异较大</p>
        `;
        matchClass = 'error';
    } else if (matchResult.hasGoodMatch) {
        matchHtml = `
            <h4>✅ 发现 ${matchResult.matchCount} 个匹配的品牌颜色</h4>
            <p>图片色彩与 ${currentBrand.name} 品牌标准色匹配度良好</p>
        `;
        matchClass = '';
    } else {
        matchHtml = `
            <h4>⚠️ 发现 ${matchResult.matchCount} 个近似的品牌颜色</h4>
            <p>建议调整颜色以更接近品牌标准色</p>
        `;
        matchClass = 'warning';
    }

    const matchElement = document.getElementById('colorMatch');
    matchElement.innerHTML = matchHtml;
    matchElement.className = 'match-result ' + matchClass;

    // 显示详细说明
    document.getElementById('detailsText').innerHTML = `
        <p><strong>分析结果：</strong></p>
        <ul>
            ${scoreResult.details.map(d => `<li>${d}</li>`).join('')}
        </ul>
        <p style="margin-top: 15px;">
            <strong>综合评价：</strong>
            ${getScoreLevelText(scoreResult.level)}
        </p>
    `;

    // 显示改进建议
    const suggestionsHtml = suggestions.map(s => `<li>${s}</li>`).join('');
    document.getElementById('suggestionsList').innerHTML = suggestionsHtml;

    // 显示结果区域
    resultSection.classList.remove('hidden');

    // 平滑滚动到结果区域
    resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * 获取评分等级文本
 */
function getScoreLevelText(level) {
    const texts = {
        excellent: '优秀！图片色彩完全符合品牌规范',
        good: '良好，图片色彩基本符合品牌规范',
        fair: '一般，建议参考品牌标准色进行调整',
        poor: '较差，建议重新设计配色方案'
    };
    return texts[level] || texts.fair;
}

/**
 * 显示加载动画
 */
function showLoading() {
    loadingOverlay.classList.remove('hidden');
}

/**
 * 隐藏加载动画
 */
function hideLoading() {
    loadingOverlay.classList.add('hidden');
}
