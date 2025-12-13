// Dashboard JavaScript - Article Analysis Dashboard

// State management
const state = {
    currentPage: 1,
    pageSize: 20,
    filters: {
        theme: '',
        school: '',
        minScore: null,
        sortBy: 'final_score',
        sortOrder: 'desc'
    },
    stats: null,
    articles: []
};

// Initialize dashboard
document.addEventListener('DOMContentLoaded', async () => {
    await loadStats();
    await loadArticles();

    // Set up filter listeners
    setupFilterListeners();
});

// Load statistics
async function loadStats() {
    try {
        const response = await fetch('/api/analysis/stats', {
            headers: { 'Accept': 'application/json' }
        });
        const stats = await response.json();
        state.stats = stats;

        // Update stat cards
        document.getElementById('totalArticles').textContent = stats.total_articles;
        document.getElementById('analyzedCount').textContent = stats.analyzed_count;
        document.getElementById('avgScore').textContent = stats.average_scores.final_score.toFixed(1);
        document.getElementById('pendingAnalysis').textContent = stats.pending_analysis;

        // Render charts
        renderThemeChart(stats.theme_distribution);
        renderScoreChart(stats.score_distribution);

    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load articles
async function loadArticles() {
    try {
        const params = new URLSearchParams({
            page: state.currentPage,
            page_size: state.pageSize,
            sort_by: state.filters.sortBy,
            sort_order: state.filters.sortOrder
        });

        if (state.filters.theme) params.append('theme', state.filters.theme);
        if (state.filters.school) params.append('school', state.filters.school);
        if (state.filters.minScore !== null) params.append('min_score', state.filters.minScore);

        const response = await fetch(`/api/analysis/articles?${params}`, {
            headers: { 'Accept': 'application/json' }
        });
        const data = await response.json();

        state.articles = data.items;

        // Update pagination info
        const paginationInfo = `第 ${data.page} 页 / 共 ${data.total_pages} 页 (总计 ${data.total} 篇)`;
        document.getElementById('paginationInfo').textContent = paginationInfo;

        // Render articles
        renderArticles(data.items);

        // Render pagination
        renderPagination(data.page, data.total_pages);

    } catch (error) {
        console.error('Error loading articles:', error);
        document.getElementById('articlesGrid').innerHTML = `
            <div class="loading">加载失败，请重试</div>
        `;
    }
}

// Render articles grid
function renderArticles(articles) {
    const grid = document.getElementById('articlesGrid');

    if (articles.length === 0) {
        grid.innerHTML = '<div class="loading">暂无数据</div>';
        return;
    }

    grid.innerHTML = articles.map(article => `
        <div class="article-card" onclick="showArticleDetail('${article.id}')">
            <div class="article-score">${article.final_score}</div>
            <h3 class="article-title">${escapeHtml(article.title)}</h3>
            <div class="article-meta">
                ${article.school_name ? `<span class="meta-tag school">🏫 ${escapeHtml(article.school_name)}</span>` : ''}
                ${article.content_theme ? `<span class="meta-tag theme">📋 ${escapeHtml(article.content_theme)}</span>` : ''}
                ${article.content_format_suggestion ? `<span class="meta-tag">📝 ${escapeHtml(article.content_format_suggestion)}</span>` : ''}
            </div>
            ${article.summary ? `<p class="article-summary">${escapeHtml(article.summary)}</p>` : ''}
            <div class="article-scores">
                <div class="score-item">
                    <div class="score-item-label">主题重要性</div>
                    <div class="score-item-value">${article.theme_importance_score}/10</div>
                </div>
                <div class="score-item">
                    <div class="score-item-label">洞察深度</div>
                    <div class="score-item-value">${article.insight_depth_score}/10</div>
                </div>
                <div class="score-item">
                    <div class="score-item-label">内容稀缺性</div>
                    <div class="score-item-value">${article.uniqueness_score}/10</div>
                </div>
            </div>
        </div>
    `).join('');
}

// Render theme chart
function renderThemeChart(themeData) {
    const container = document.getElementById('themeChart');
    const entries = Object.entries(themeData).sort((a, b) => b[1] - a[1]);
    const maxValue = Math.max(...entries.map(e => e[1]));

    container.innerHTML = entries.map(([theme, count]) => {
        const percentage = (count / maxValue) * 100;
        return `
            <div class="chart-bar">
                <div class="chart-label">${escapeHtml(theme)}</div>
                <div class="chart-bar-container">
                    <div class="chart-bar-fill" style="width: ${percentage}%"></div>
                </div>
                <div class="chart-value">${count}</div>
            </div>
        `;
    }).join('');
}

// Render score chart
function renderScoreChart(scoreData) {
    const container = document.getElementById('scoreChart');
    const entries = Object.entries(scoreData);
    const maxValue = Math.max(...entries.map(e => e[1]));

    container.innerHTML = entries.map(([range, count]) => {
        const percentage = maxValue > 0 ? (count / maxValue) * 100 : 0;
        return `
            <div class="chart-bar">
                <div class="chart-label">${range} 分</div>
                <div class="chart-bar-container">
                    <div class="chart-bar-fill" style="width: ${percentage}%"></div>
                </div>
                <div class="chart-value">${count}</div>
            </div>
        `;
    }).join('');
}

// Render pagination
function renderPagination(currentPage, totalPages) {
    const container = document.getElementById('pagination');

    if (totalPages <= 1) {
        container.innerHTML = '';
        return;
    }

    let html = '';

    // Previous button
    if (currentPage > 1) {
        html += `<button class="page-btn" onclick="goToPage(${currentPage - 1})">上一页</button>`;
    }

    // Page numbers
    const maxButtons = 5;
    let startPage = Math.max(1, currentPage - Math.floor(maxButtons / 2));
    let endPage = Math.min(totalPages, startPage + maxButtons - 1);

    if (endPage - startPage < maxButtons - 1) {
        startPage = Math.max(1, endPage - maxButtons + 1);
    }

    for (let i = startPage; i <= endPage; i++) {
        const activeClass = i === currentPage ? 'active' : '';
        html += `<button class="page-btn ${activeClass}" onclick="goToPage(${i})">${i}</button>`;
    }

    // Next button
    if (currentPage < totalPages) {
        html += `<button class="page-btn" onclick="goToPage(${currentPage + 1})">下一页</button>`;
    }

    container.innerHTML = html;
}

// Go to page
function goToPage(page) {
    state.currentPage = page;
    loadArticles();
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Setup filter listeners
function setupFilterListeners() {
    // Apply filters on Enter key
    document.querySelectorAll('.filter-group input, .filter-group select').forEach(element => {
        element.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                applyFilters();
            }
        });
    });
}

// Apply filters
function applyFilters() {
    state.filters.theme = document.getElementById('themeFilter').value;
    state.filters.school = document.getElementById('schoolFilter').value.trim();
    state.filters.minScore = parseInt(document.getElementById('scoreFilter').value) || null;
    state.filters.sortBy = document.getElementById('sortBy').value;
    state.currentPage = 1;
    loadArticles();
}

// Reset filters
function resetFilters() {
    document.getElementById('themeFilter').value = '';
    document.getElementById('schoolFilter').value = '';
    document.getElementById('scoreFilter').value = '';
    document.getElementById('sortBy').value = 'final_score';

    state.filters = {
        theme: '',
        school: '',
        minScore: null,
        sortBy: 'final_score',
        sortOrder: 'desc'
    };
    state.currentPage = 1;

    loadArticles();
}

// Show article detail modal
async function showArticleDetail(articleId) {
    try {
        const response = await fetch(`/api/analysis/article/${articleId}`, {
            headers: { 'Accept': 'application/json' }
        });
        const article = await response.json();

        const modalContent = document.getElementById('modalContent');
        modalContent.innerHTML = `
            <h2>${escapeHtml(article.title)}</h2>
            
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin: 1.5rem 0;">
                <div class="stat-card">
                    <div class="stat-icon">⭐</div>
                    <div class="stat-content">
                        <div class="stat-value">${article.final_score}</div>
                        <div class="stat-label">综合得分</div>
                    </div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">🎯</div>
                    <div class="stat-content">
                        <div class="stat-value">${article.theme_importance_score}/10</div>
                        <div class="stat-label">主题重要性</div>
                    </div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">💡</div>
                    <div class="stat-content">
                        <div class="stat-value">${article.insight_depth_score}/10</div>
                        <div class="stat-label">洞察深度</div>
                    </div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">✨</div>
                    <div class="stat-content">
                        <div class="stat-value">${article.uniqueness_score}/10</div>
                        <div class="stat-label">内容稀缺性</div>
                    </div>
                </div>
            </div>
            
            <div style="background: var(--bg-tertiary); padding: 1rem; border-radius: var(--radius-md); margin-bottom: 1rem;">
                <p style="margin: 0; color: var(--text-secondary); font-style: italic;">"${escapeHtml(article.score_rationale || '')}"</p>
            </div>
            
            ${article.school_name ? `<p><strong>学校:</strong> ${escapeHtml(article.school_name)}</p>` : ''}
            ${article.content_theme ? `<p><strong>主题:</strong> ${escapeHtml(article.content_theme)}</p>` : ''}
            ${article.content_format_suggestion ? `<p><strong>内容形式:</strong> ${escapeHtml(article.content_format_suggestion)}</p>` : ''}
            
            ${article.target_audience && article.target_audience.length > 0 ? `
                <p><strong>目标受众:</strong> ${article.target_audience.map(a => escapeHtml(a)).join(', ')}</p>
            ` : ''}
            
            ${article.keywords && article.keywords.length > 0 ? `
                <p><strong>关键词:</strong> ${article.keywords.map(k => `<span class="meta-tag">${escapeHtml(k)}</span>`).join(' ')}</p>
            ` : ''}
            
            ${article.summary ? `
                <div style="margin: 1.5rem 0;">
                    <h3>文章摘要</h3>
                    <p style="color: var(--text-secondary); line-height: 1.8;">${escapeHtml(article.summary)}</p>
                </div>
            ` : ''}
            
            ${article.potential_value ? `
                <div style="margin: 1.5rem 0;">
                    <h3>商业价值</h3>
                    <p style="color: var(--text-secondary); line-height: 1.8;">${escapeHtml(article.potential_value)}</p>
                </div>
            ` : ''}
            
            <div style="margin-top: 1.5rem; padding-top: 1.5rem; border-top: 1px solid var(--border);">
                <a href="${escapeHtml(article.url)}" target="_blank" class="btn-primary" style="display: inline-block; text-decoration: none;">
                    查看原文 →
                </a>
            </div>
        `;

        document.getElementById('articleModal').style.display = 'block';

    } catch (error) {
        console.error('Error loading article detail:', error);
        alert('加载文章详情失败，请重试');
    }
}

// Close modal
function closeModal() {
    document.getElementById('articleModal').style.display = 'none';
}

// Close modal on outside click
window.onclick = function (event) {
    const modal = document.getElementById('articleModal');
    if (event.target === modal) {
        modal.style.display = 'none';
    }
}

// Utility function to escape HTML
function escapeHtml(text) {
    if (!text) return '';
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.toString().replace(/[&<>"']/g, m => map[m]);
}
