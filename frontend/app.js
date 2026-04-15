/**
 * AI前沿日报 - 前端交互
 */

// 全局状态
let currentData = null;
let currentFilter = 'all';
let currentSort = 'final';

// API基础路径
const API_BASE = '/api';

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    loadDailyData();
    loadHistory();
});

/**
 * 加载今日日报
 */
async function loadDailyData() {
    showLoading(true);

    try {
        const response = await fetch(`${API_BASE}/daily`);
        const result = await response.json();

        if (result.success) {
            currentData = result.data;
            renderData(currentData);
        } else {
            showError('加载数据失败');
        }
    } catch (error) {
        console.error('加载数据失败:', error);
        showError('加载数据失败，请检查服务是否启动');
    }

    showLoading(false);
}

/**
 * 刷新数据
 */
async function refreshData() {
    const btn = document.getElementById('refresh-btn');
    btn.disabled = true;

    showLoading(true);

    try {
        const response = await fetch(`${API_BASE}/refresh`);
        const result = await response.json();

        if (result.success) {
            currentData = result.data;
            renderData(currentData);
            showNotification('刷新成功！');
        } else {
            showNotification('刷新失败: ' + result.message, 'error');
        }
    } catch (error) {
        console.error('刷新失败:', error);
        showNotification('刷新失败，请稍后重试', 'error');
    }

    btn.disabled = false;
    showLoading(false);
}

/**
 * 加载历史记录
 */
async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/history`);
        const result = await response.json();

        if (result.success) {
            renderHistory(result.data);
        }
    } catch (error) {
        console.error('加载历史失败:', error);
    }
}

/**
 * 渲染数据
 */
function renderData(data) {
    if (!data) return;

    // 更新时间
    document.getElementById('update-time').textContent =
        `更新于 ${formatTime(data.generated_at)}`;

    // 更新统计
    const stats = data.stats || {};
    document.getElementById('stat-total').textContent = stats.total_items || 0;
    document.getElementById('stat-elite').textContent = stats.elite_items || 0;
    document.getElementById('stat-github').textContent = stats.by_source?.github || 0;
    document.getElementById('stat-hn').textContent = stats.by_source?.hackernews || 0;
    document.getElementById('stat-arxiv').textContent = stats.by_source?.arxiv || 0;
    document.getElementById('stat-domestic').textContent =
        (stats.by_source?.juejin || 0) + (stats.by_source?.zhihu || 0);

    // 渲染列表
    filterItems(currentFilter);
}

/**
 * 渲染列表
 */
function renderItems(items) {
    const container = document.getElementById('items-list');

    if (!items || items.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="icon">📭</div>
                <p>暂无内容</p>
            </div>
        `;
        return;
    }

    container.innerHTML = items.map((item, index) => `
        <div class="item-card ${item.source}" onclick="openItem('${item.url}')">
            <div class="item-header">
                <a href="${item.url}" target="_blank" class="item-title" onclick="event.stopPropagation()">
                    ${escapeHtml(item.title || item.name || 'Untitled')}
                </a>
                <span class="item-source ${item.source}">${getSourceName(item.source)}</span>
            </div>
            ${item.description || item.abstract ?
                `<div class="item-description">${escapeHtml(item.description || item.abstract)}</div>`
                : ''}
            <div class="item-meta">
                ${getMetaHtml(item)}
            </div>
            <div class="score-bar">
                <div class="final-score">
                    <span class="score-value">${item.final_score}</span>
                    <span class="score-label">综合</span>
                </div>
                <div class="score-item">
                    <span class="score-value hot">${item.hot_score}</span>
                    <span class="score-label">热度</span>
                </div>
                <div class="score-item">
                    <span class="score-value authority">${item.authority_score}</span>
                    <span class="score-label">权威</span>
                </div>
                <div class="score-item">
                    <span class="score-value utility">${item.utility_score}</span>
                    <span class="score-label">实用</span>
                </div>
                <div class="score-item">
                    <span class="score-value innovation">${item.innovation_score}</span>
                    <span class="score-label">创新</span>
                </div>
            </div>
        </div>
    `).join('');
}

/**
 * 筛选内容
 */
function filterItems(filter) {
    currentFilter = filter;

    // 更新标签状态
    document.querySelectorAll('.filter-tab').forEach(tab => {
        tab.classList.toggle('active', tab.dataset.filter === filter);
    });

    // 获取数据
    let items = [];
    if (filter === 'all') {
        items = currentData?.elite || currentData?.all_items || [];
    } else if (filter === 'domestic') {
        const bySource = currentData?.by_source || {};
        items = [...(bySource.juejin || []), ...(bySource.zhihu || [])];
    } else {
        items = currentData?.by_source?.[filter] || [];
    }

    // 排序
    sortItemsInternal(items);

    // 渲染
    renderItems(items);
}

/**
 * 排序内容
 */
function sortItems() {
    currentSort = document.getElementById('sort-select').value;
    filterItems(currentFilter);
}

function sortItemsInternal(items) {
    const sortKey = currentSort === 'final' ? 'final_score' :
                    currentSort === 'hot' ? 'hot_score' :
                    currentSort === 'utility' ? 'utility_score' :
                    'innovation_score';

    items.sort((a, b) => b[sortKey] - a[sortKey]);
}

/**
 * 渲染历史记录
 */
function renderHistory(history) {
    const container = document.getElementById('history-list');

    if (!history || history.length === 0) {
        container.innerHTML = '<span class="history-item">暂无历史记录</span>';
        return;
    }

    container.innerHTML = history.slice(0, 7).map(item => `
        <div class="history-item" onclick="loadHistoryDate('${item.date}')">
            <span class="date">${item.date}</span>
            <span class="count">${item.stats?.elite_items || 0} 精华</span>
        </div>
    `).join('');
}

/**
 * 加载历史日期
 */
async function loadHistoryDate(date) {
    showLoading(true);

    try {
        const response = await fetch(`${API_BASE}/history/${date}`);
        const result = await response.json();

        if (result.success) {
            currentData = result.data;
            renderData(currentData);
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    } catch (error) {
        console.error('加载历史失败:', error);
    }

    showLoading(false);
}

/**
 * 打开链接
 */
function openItem(url) {
    window.open(url, '_blank');
}

// ============ 工具函数 ============

function getSourceName(source) {
    const names = {
        'github': 'GitHub',
        'hackernews': 'HN',
        'arxiv': 'arXiv',
        'juejin': '掘金',
        'zhihu': '知乎'
    };
    return names[source] || source;
}

function getMetaHtml(item) {
    const parts = [];

    if (item.source === 'github') {
        if (item.stars) parts.push(`<span>⭐ ${formatNumber(item.stars)}</span>`);
        if (item.stars_today) parts.push(`<span>🔥 +${formatNumber(item.stars_today)} today</span>`);
        if (item.language) parts.push(`<span>💻 ${item.language}</span>`);
    } else if (item.source === 'hackernews') {
        if (item.points) parts.push(`<span>👍 ${item.points}</span>`);
        if (item.comments) parts.push(`<span>💬 ${item.comments}</span>`);
    } else if (item.source === 'arxiv') {
        if (item.authors?.length) parts.push(`<span>👥 ${item.authors.slice(0, 2).join(', ')}${item.authors.length > 2 ? '...' : ''}</span>`);
        if (item.published) parts.push(`<span>📅 ${item.published}</span>`);
    } else {
        if (item.likes) parts.push(`<span>👍 ${formatNumber(item.likes)}</span>`);
        if (item.views) parts.push(`<span>👁 ${formatNumber(item.views)}</span>`);
        if (item.comments) parts.push(`<span>💬 ${item.comments}</span>`);
    }

    return parts.join('');
}

function formatNumber(num) {
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
}

function formatTime(isoString) {
    if (!isoString) return '';
    const date = new Date(isoString);
    return date.toLocaleString('zh-CN', {
        month: 'numeric',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showLoading(show) {
    document.getElementById('loading').classList.toggle('show', show);
}

function showNotification(message, type = 'success') {
    // 简单的通知实现
    alert(message);
}

function showError(message) {
    const container = document.getElementById('items-list');
    container.innerHTML = `
        <div class="empty-state">
            <div class="icon">❌</div>
            <p>${message}</p>
            <button onclick="refreshData()" class="refresh-btn" style="margin-top: 16px;">
                🔄 重新加载
            </button>
        </div>
    `;
}
