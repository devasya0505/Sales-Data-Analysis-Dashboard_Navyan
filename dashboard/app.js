/**
 * Sales Data Analysis Dashboard — Interactive App Logic
 * ======================================================
 * Loads cleaned sales data, renders Chart.js visualizations,
 * implements filtering (Region, Category, Year), and manages
 * dynamic KPI card updates.
 *
 * Author: Devasya Patel
 * Project: Sales Data Analysis Dashboard
 */

// ─── Chart Color Palette ─────────────────────────────────────
const COLORS = {
    cyan:     '#06d6a0',
    purple:   '#8b5cf6',
    blue:     '#3b82f6',
    pink:     '#ec4899',
    amber:    '#f59e0b',
    red:      '#ef4444',
    emerald:  '#10b981',
    sky:      '#0ea5e9',
    orange:   '#f97316',
    indigo:   '#6366f1',
    textPrimary:   '#f1f5f9',
    textSecondary: '#94a3b8',
    textMuted:     '#64748b',
    gridColor:     'rgba(148, 163, 184, 0.08)',
    bgCard:        '#151d33',
};

const CATEGORY_COLORS = {
    'Technology':      COLORS.cyan,
    'Office Supplies': COLORS.purple,
    'Furniture':       COLORS.amber,
};

const REGION_COLORS = {
    'West':    COLORS.cyan,
    'East':    COLORS.purple,
    'Central': COLORS.emerald,
    'South':   COLORS.amber,
};

const CHART_PALETTE = [
    COLORS.cyan, COLORS.purple, COLORS.blue, COLORS.pink,
    COLORS.amber, COLORS.emerald, COLORS.sky, COLORS.orange,
    COLORS.indigo, COLORS.red,
];

// ─── Global State ────────────────────────────────────────────
let rawData = [];
let filteredData = [];
let charts = {};

// ─── Chart.js Global Defaults ────────────────────────────────
Chart.defaults.color = COLORS.textSecondary;
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.font.size = 12;
Chart.defaults.plugins.legend.labels.usePointStyle = true;
Chart.defaults.plugins.legend.labels.padding = 16;
Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(15, 22, 41, 0.95)';
Chart.defaults.plugins.tooltip.titleColor = COLORS.textPrimary;
Chart.defaults.plugins.tooltip.bodyColor = COLORS.textSecondary;
Chart.defaults.plugins.tooltip.borderColor = 'rgba(148, 163, 184, 0.15)';
Chart.defaults.plugins.tooltip.borderWidth = 1;
Chart.defaults.plugins.tooltip.padding = 12;
Chart.defaults.plugins.tooltip.cornerRadius = 8;
Chart.defaults.plugins.tooltip.displayColors = true;
Chart.defaults.scale.grid.color = COLORS.gridColor;

// ─── Utility Functions ───────────────────────────────────────
function hexToRgba(hex, alpha) {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

function formatCurrency(val) {
    if (val >= 1_000_000) return '$' + (val / 1_000_000).toFixed(2) + 'M';
    if (val >= 1_000) return '$' + (val / 1_000).toFixed(1) + 'K';
    return '$' + val.toFixed(2);
}

function formatNumber(val) {
    return val.toLocaleString('en-US');
}

function groupBy(arr, key) {
    return arr.reduce((acc, item) => {
        const k = item[key];
        (acc[k] = acc[k] || []).push(item);
        return acc;
    }, {});
}

function sumField(arr, field) {
    return arr.reduce((s, item) => s + (parseFloat(item[field]) || 0), 0);
}

function uniqueValues(arr, field) {
    return [...new Set(arr.map(item => item[field]))].sort();
}

// ─── Data Loading ────────────────────────────────────────────
async function loadData() {
    try {
        const response = await fetch('data/dashboard_data.json');
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        rawData = await response.json();
        filteredData = [...rawData];
        return true;
    } catch (err) {
        console.error('Failed to load data:', err);
        document.querySelector('.loading-text').textContent = 'Error loading data. Please check console.';
        return false;
    }
}

// ─── Filter Setup ────────────────────────────────────────────
function populateFilters() {
    const regionSelect = document.getElementById('filter-region');
    const categorySelect = document.getElementById('filter-category');
    const yearSelect = document.getElementById('filter-year');

    uniqueValues(rawData, 'Region').forEach(val => {
        regionSelect.add(new Option(val, val));
    });

    uniqueValues(rawData, 'Category').forEach(val => {
        categorySelect.add(new Option(val, val));
    });

    uniqueValues(rawData, 'Year').forEach(val => {
        yearSelect.add(new Option(val, val));
    });
}

function getFilteredData() {
    const region = document.getElementById('filter-region').value;
    const category = document.getElementById('filter-category').value;
    const year = document.getElementById('filter-year').value;

    let data = [...rawData];

    if (region) data = data.filter(d => d.Region === region);
    if (category) data = data.filter(d => d.Category === category);
    if (year) data = data.filter(d => String(d.Year) === year);

    return data;
}

function onFilterChange() {
    filteredData = getFilteredData();
    updateKPIs();
    updateAllCharts();
    updateTable();
}

function resetFilters() {
    document.getElementById('filter-region').value = '';
    document.getElementById('filter-category').value = '';
    document.getElementById('filter-year').value = '';
    onFilterChange();
}

// ─── KPI Cards ───────────────────────────────────────────────
function updateKPIs() {
    const totalSales = sumField(filteredData, 'Sales');
    const totalProfit = sumField(filteredData, 'Profit');
    const uniqueOrders = new Set(filteredData.map(d => d['Order ID'])).size;
    const avgOrderValue = uniqueOrders > 0 ? totalSales / uniqueOrders : 0;

    animateValue('kpi-total-sales', totalSales, formatCurrency);
    animateValue('kpi-total-profit', totalProfit, formatCurrency);
    animateValue('kpi-total-orders', uniqueOrders, formatNumber);
    animateValue('kpi-avg-order', avgOrderValue, formatCurrency);

    // Update subtitles
    const profitMargin = totalSales > 0 ? (totalProfit / totalSales * 100).toFixed(1) : '0.0';
    document.getElementById('kpi-profit-margin-text').textContent = `${profitMargin}% profit margin`;

    const totalItems = filteredData.reduce((s, d) => s + (parseInt(d.Quantity) || 0), 0);
    document.getElementById('kpi-items-text').textContent = `${formatNumber(totalItems)} items sold`;
}

function animateValue(elementId, targetValue, formatter) {
    const el = document.getElementById(elementId);
    const startValue = parseFloat(el.dataset.currentValue) || 0;
    const diff = targetValue - startValue;
    const duration = 600;
    const startTime = performance.now();

    function step(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        // Ease out cubic
        const eased = 1 - Math.pow(1 - progress, 3);
        const currentVal = startValue + diff * eased;

        el.textContent = formatter(currentVal);

        if (progress < 1) {
            requestAnimationFrame(step);
        } else {
            el.textContent = formatter(targetValue);
            el.dataset.currentValue = targetValue;
        }
    }

    requestAnimationFrame(step);
}

// ─── Chart: Monthly Sales Trend ──────────────────────────────
function createMonthlySalesChart() {
    const ctx = document.getElementById('chart-monthly-trend').getContext('2d');

    const monthly = {};
    filteredData.forEach(d => {
        const key = d['Order Date'].substring(0, 7); // YYYY-MM
        if (!monthly[key]) monthly[key] = { sales: 0, profit: 0 };
        monthly[key].sales += parseFloat(d.Sales) || 0;
        monthly[key].profit += parseFloat(d.Profit) || 0;
    });

    const sortedKeys = Object.keys(monthly).sort();
    const labels = sortedKeys.map(k => {
        const [y, m] = k.split('-');
        const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
        return `${months[parseInt(m)-1]} ${y.slice(2)}`;
    });

    charts.monthly = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [
                {
                    label: 'Sales',
                    data: sortedKeys.map(k => monthly[k].sales),
                    borderColor: COLORS.cyan,
                    backgroundColor: 'rgba(6, 214, 160, 0.08)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 2.5,
                    pointRadius: 0,
                    pointHoverRadius: 6,
                    pointHoverBackgroundColor: COLORS.cyan,
                    pointHoverBorderColor: '#fff',
                    pointHoverBorderWidth: 2,
                },
                {
                    label: 'Profit',
                    data: sortedKeys.map(k => monthly[k].profit),
                    borderColor: COLORS.purple,
                    backgroundColor: 'rgba(139, 92, 246, 0.08)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 2.5,
                    pointRadius: 0,
                    pointHoverRadius: 6,
                    pointHoverBackgroundColor: COLORS.purple,
                    pointHoverBorderColor: '#fff',
                    pointHoverBorderWidth: 2,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            scales: {
                x: {
                    ticks: { maxTicksLimit: 12, maxRotation: 0 },
                    border: { display: false },
                },
                y: {
                    ticks: {
                        callback: val => formatCurrency(val),
                        maxTicksLimit: 6,
                    },
                    border: { display: false },
                }
            },
            plugins: {
                tooltip: {
                    callbacks: {
                        label: ctx => `${ctx.dataset.label}: ${formatCurrency(ctx.parsed.y)}`
                    }
                }
            }
        }
    });
}

// ─── Chart: Sales by Category (Doughnut) ─────────────────────
function createCategoryChart() {
    const ctx = document.getElementById('chart-category').getContext('2d');

    const catData = {};
    filteredData.forEach(d => {
        const cat = d.Category;
        catData[cat] = (catData[cat] || 0) + (parseFloat(d.Sales) || 0);
    });

    const labels = Object.keys(catData).sort((a, b) => catData[b] - catData[a]);
    const values = labels.map(l => catData[l]);
    const colors = labels.map(l => CATEGORY_COLORS[l] || COLORS.blue);

    charts.category = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data: values,
                backgroundColor: colors,
                borderColor: COLORS.bgCard,
                borderWidth: 3,
                hoverOffset: 8,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { padding: 20, font: { size: 12 } }
                },
                tooltip: {
                    callbacks: {
                        label: ctx => {
                            const total = ctx.dataset.data.reduce((a, b) => a + b, 0);
                            const pct = ((ctx.parsed / total) * 100).toFixed(1);
                            return `${ctx.label}: ${formatCurrency(ctx.parsed)} (${pct}%)`;
                        }
                    }
                }
            }
        }
    });
}

// ─── Chart: Sales by Region (Bar) ────────────────────────────
function createRegionChart() {
    const ctx = document.getElementById('chart-region').getContext('2d');

    const regionData = {};
    filteredData.forEach(d => {
        const r = d.Region;
        if (!regionData[r]) regionData[r] = { sales: 0, profit: 0 };
        regionData[r].sales += parseFloat(d.Sales) || 0;
        regionData[r].profit += parseFloat(d.Profit) || 0;
    });

    const labels = Object.keys(regionData).sort((a, b) => regionData[b].sales - regionData[a].sales);
    const colors = labels.map(l => REGION_COLORS[l] || COLORS.blue);

    charts.region = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                {
                    label: 'Sales',
                    data: labels.map(l => regionData[l].sales),
                    backgroundColor: colors.map(c => hexToRgba(c, 0.6)),
                    borderColor: colors,
                    borderWidth: 2,
                    borderRadius: 8,
                    barPercentage: 0.7,
                },
                {
                    label: 'Profit',
                    data: labels.map(l => regionData[l].profit),
                    backgroundColor: colors.map(c => hexToRgba(c, 0.25)),
                    borderColor: colors.map(c => hexToRgba(c, 0.65)),
                    borderWidth: 2,
                    borderRadius: 8,
                    barPercentage: 0.7,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { border: { display: false } },
                y: {
                    ticks: {
                        callback: val => formatCurrency(val),
                        maxTicksLimit: 6,
                    },
                    border: { display: false },
                }
            },
            plugins: {
                tooltip: {
                    callbacks: {
                        label: ctx => `${ctx.dataset.label}: ${formatCurrency(ctx.parsed.y)}`
                    }
                }
            }
        }
    });
}

// ─── Chart: Top 10 Products by Profit ────────────────────────
function createTopProductsChart() {
    const ctx = document.getElementById('chart-top-products').getContext('2d');

    const productData = {};
    filteredData.forEach(d => {
        const name = d['Product Name'];
        productData[name] = (productData[name] || 0) + (parseFloat(d.Profit) || 0);
    });

    const sorted = Object.entries(productData).sort((a, b) => b[1] - a[1]).slice(0, 10);
    const labels = sorted.map(s => s[0].length > 30 ? s[0].substring(0, 28) + '…' : s[0]);
    const values = sorted.map(s => s[1]);
    const colors = values.map(v => v >= 0 ? COLORS.cyan : COLORS.red);

    charts.topProducts = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Profit',
                data: values,
                backgroundColor: colors.map(c => hexToRgba(c, 0.55)),
                borderColor: colors,
                borderWidth: 2,
                borderRadius: 6,
                barPercentage: 0.7,
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    ticks: {
                        callback: val => formatCurrency(val),
                        maxTicksLimit: 6,
                    },
                    border: { display: false },
                },
                y: {
                    ticks: { font: { size: 11 } },
                    border: { display: false },
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: ctx => `Profit: ${formatCurrency(ctx.parsed.x)}`
                    }
                }
            }
        }
    });
}

// ─── Chart: Sub-Category Performance ─────────────────────────
function createSubCategoryChart() {
    const ctx = document.getElementById('chart-subcategory').getContext('2d');

    const subData = {};
    filteredData.forEach(d => {
        const sub = d['Sub-Category'];
        if (!subData[sub]) subData[sub] = { sales: 0, profit: 0, category: d.Category };
        subData[sub].sales += parseFloat(d.Sales) || 0;
        subData[sub].profit += parseFloat(d.Profit) || 0;
    });

    const sorted = Object.entries(subData).sort((a, b) => b[1].sales - a[1].sales);
    const labels = sorted.map(s => s[0]);
    const salesVals = sorted.map(s => s[1].sales);
    const profitVals = sorted.map(s => s[1].profit);
    const colors = sorted.map(s => CATEGORY_COLORS[s[1].category] || COLORS.blue);

    charts.subCategory = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                {
                    label: 'Sales',
                    data: salesVals,
                    backgroundColor: colors.map(c => hexToRgba(c, 0.55)),
                    borderColor: colors,
                    borderWidth: 2,
                    borderRadius: 6,
                    barPercentage: 0.7,
                },
                {
                    label: 'Profit',
                    data: profitVals,
                    backgroundColor: hexToRgba(COLORS.emerald, 0.35),
                    borderColor: COLORS.emerald,
                    borderWidth: 2,
                    borderRadius: 6,
                    barPercentage: 0.7,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    ticks: { maxRotation: 45, font: { size: 10 } },
                    border: { display: false },
                },
                y: {
                    ticks: {
                        callback: val => formatCurrency(val),
                        maxTicksLimit: 6,
                    },
                    border: { display: false },
                }
            },
            plugins: {
                tooltip: {
                    callbacks: {
                        label: ctx => `${ctx.dataset.label}: ${formatCurrency(ctx.parsed.y)}`
                    }
                }
            }
        }
    });
}

// ─── Chart: Monthly Seasonal Pattern ─────────────────────────
function createSeasonalChart() {
    const ctx = document.getElementById('chart-seasonal').getContext('2d');

    const yearlyMonthly = {};
    filteredData.forEach(d => {
        const year = d.Year;
        const month = new Date(d['Order Date']).getMonth();
        if (!yearlyMonthly[year]) yearlyMonthly[year] = Array(12).fill(0);
        yearlyMonthly[year][month] += parseFloat(d.Sales) || 0;
    });

    const years = Object.keys(yearlyMonthly).sort();
    const monthLabels = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    const yearColors = [COLORS.cyan, COLORS.purple, COLORS.amber, COLORS.pink, COLORS.blue];

    const datasets = years.map((year, i) => ({
        label: year,
        data: yearlyMonthly[year],
        borderColor: yearColors[i % yearColors.length],
        backgroundColor: hexToRgba(yearColors[i % yearColors.length], 0.08),
        fill: false,
        tension: 0.4,
        borderWidth: 2.5,
        pointRadius: 3,
        pointHoverRadius: 6,
        pointBackgroundColor: yearColors[i % yearColors.length],
        pointHoverBorderColor: '#fff',
        pointHoverBorderWidth: 2,
    }));

    charts.seasonal = new Chart(ctx, {
        type: 'line',
        data: { labels: monthLabels, datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            scales: {
                x: { border: { display: false } },
                y: {
                    ticks: {
                        callback: val => formatCurrency(val),
                        maxTicksLimit: 6,
                    },
                    border: { display: false },
                }
            },
            plugins: {
                tooltip: {
                    callbacks: {
                        label: ctx => `${ctx.dataset.label}: ${formatCurrency(ctx.parsed.y)}`
                    }
                }
            }
        }
    });
}

// ─── Update All Charts ───────────────────────────────────────
function updateAllCharts() {
    // Destroy existing charts
    Object.values(charts).forEach(chart => chart.destroy());
    charts = {};

    // Recreate with filtered data
    createMonthlySalesChart();
    createCategoryChart();
    createRegionChart();
    createTopProductsChart();
    createSubCategoryChart();
    createSeasonalChart();
}

// ─── Data Table ──────────────────────────────────────────────
let tableSortField = 'Sales';
let tableSortAsc = false;

function updateTable() {
    // Aggregate by Sub-Category
    const subData = {};
    filteredData.forEach(d => {
        const sub = d['Sub-Category'];
        if (!subData[sub]) subData[sub] = {
            subCategory: sub,
            category: d.Category,
            sales: 0, profit: 0, quantity: 0, orders: new Set()
        };
        subData[sub].sales += parseFloat(d.Sales) || 0;
        subData[sub].profit += parseFloat(d.Profit) || 0;
        subData[sub].quantity += parseInt(d.Quantity) || 0;
        subData[sub].orders.add(d['Order ID']);
    });

    let tableData = Object.values(subData).map(d => ({
        ...d,
        orderCount: d.orders.size,
        profitMargin: d.sales > 0 ? (d.profit / d.sales * 100) : 0,
    }));

    // Sort
    tableData.sort((a, b) => {
        let aVal = a[tableSortField];
        let bVal = b[tableSortField];
        if (typeof aVal === 'string') {
            return tableSortAsc ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal);
        }
        return tableSortAsc ? aVal - bVal : bVal - aVal;
    });

    // Update count
    document.getElementById('table-count').textContent = `${tableData.length} sub-categories`;

    // Render
    const tbody = document.getElementById('table-body');
    tbody.innerHTML = tableData.map(d => `
        <tr>
            <td>${d.subCategory}</td>
            <td>${d.category}</td>
            <td>${formatCurrency(d.sales)}</td>
            <td class="${d.profit >= 0 ? 'profit-positive' : 'profit-negative'}">${formatCurrency(d.profit)}</td>
            <td>${formatNumber(d.quantity)}</td>
            <td>${formatNumber(d.orderCount)}</td>
            <td class="${d.profitMargin >= 0 ? 'profit-positive' : 'profit-negative'}">${d.profitMargin.toFixed(1)}%</td>
        </tr>
    `).join('');

    // Update sort indicators
    document.querySelectorAll('.data-table th').forEach(th => {
        th.classList.remove('sorted-asc', 'sorted-desc');
    });
    const activeTh = document.querySelector(`[data-sort="${tableSortField}"]`);
    if (activeTh) {
        activeTh.classList.add(tableSortAsc ? 'sorted-asc' : 'sorted-desc');
    }
}

function onTableSort(field) {
    if (tableSortField === field) {
        tableSortAsc = !tableSortAsc;
    } else {
        tableSortField = field;
        tableSortAsc = false;
    }
    updateTable();
}

// ─── Initialize ──────────────────────────────────────────────
async function init() {
    const loaded = await loadData();
    if (!loaded) return;

    // Add Year field to raw data if missing
    rawData.forEach(d => {
        if (!d.Year) {
            d.Year = new Date(d['Order Date']).getFullYear();
        }
    });
    filteredData = [...rawData];

    populateFilters();
    updateKPIs();
    createMonthlySalesChart();
    createCategoryChart();
    createRegionChart();
    createTopProductsChart();
    createSubCategoryChart();
    createSeasonalChart();
    updateTable();

    // Event listeners
    document.getElementById('filter-region').addEventListener('change', onFilterChange);
    document.getElementById('filter-category').addEventListener('change', onFilterChange);
    document.getElementById('filter-year').addEventListener('change', onFilterChange);
    document.getElementById('btn-reset-filters').addEventListener('click', resetFilters);
    document.getElementById('btn-export-data').addEventListener('click', exportFilteredData);

    // Table sorting
    document.querySelectorAll('.data-table th[data-sort]').forEach(th => {
        th.addEventListener('click', () => onTableSort(th.dataset.sort));
    });

    // Theme and Scroll-to-Top initialization
    initTheme();
    initScrollToTop();

    // Hide loading overlay
    setTimeout(() => {
        document.getElementById('loading-overlay').classList.add('hidden');
    }, 500);
}

// ─── Theme Toggling Logic ────────────────────────────────────
const THEME_COLORS = {
    dark: {
        textPrimary:   '#f1f5f9',
        textSecondary: '#94a3b8',
        gridColor:     'rgba(148, 163, 184, 0.08)',
        tooltipBg:     'rgba(15, 22, 41, 0.95)',
        tooltipBorder: 'rgba(148, 163, 184, 0.15)',
    },
    light: {
        textPrimary:   '#0f172a',
        textSecondary: '#475569',
        gridColor:     'rgba(148, 163, 184, 0.15)',
        tooltipBg:     'rgba(255, 255, 255, 0.95)',
        tooltipBorder: 'rgba(148, 163, 184, 0.25)',
    }
};

function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    if (savedTheme === 'light') {
        document.body.classList.add('light-theme');
        setChartTheme(true);
    } else {
        setChartTheme(false);
    }
    
    document.getElementById('theme-toggle').addEventListener('click', toggleTheme);
}

function toggleTheme() {
    const isLight = document.body.classList.toggle('light-theme');
    localStorage.setItem('theme', isLight ? 'light' : 'dark');
    setChartTheme(isLight);
}

function setChartTheme(isLight) {
    const theme = isLight ? THEME_COLORS.light : THEME_COLORS.dark;

    // Update global defaults (for newly created charts)
    Chart.defaults.color = theme.textSecondary;
    Chart.defaults.scale.grid.color = theme.gridColor;
    Chart.defaults.plugins.tooltip.backgroundColor = theme.tooltipBg;
    Chart.defaults.plugins.tooltip.titleColor = theme.textPrimary;
    Chart.defaults.plugins.tooltip.bodyColor = theme.textSecondary;
    Chart.defaults.plugins.tooltip.borderColor = theme.tooltipBorder;

    // Update existing active charts
    Object.values(charts).forEach(chart => {
        // Update scales
        if (chart.options.scales) {
            Object.values(chart.options.scales).forEach(scale => {
                if (scale.ticks) scale.ticks.color = theme.textSecondary;
                if (scale.grid) scale.grid.color = theme.gridColor;
                if (scale.title) scale.title.color = theme.textSecondary;
            });
        }
        // Update legends
        if (chart.options.plugins && chart.options.plugins.legend && chart.options.plugins.legend.labels) {
            chart.options.plugins.legend.labels.color = theme.textSecondary;
        }
        // Update tooltips
        if (chart.options.plugins && chart.options.plugins.tooltip) {
            chart.options.plugins.tooltip.backgroundColor = theme.tooltipBg;
            chart.options.plugins.tooltip.titleColor = theme.textPrimary;
            chart.options.plugins.tooltip.bodyColor = theme.textSecondary;
            chart.options.plugins.tooltip.borderColor = theme.tooltipBorder;
        }
        // Update doughnut border
        if (chart.config.type === 'doughnut') {
            chart.data.datasets.forEach(dataset => {
                dataset.borderColor = isLight ? '#ffffff' : '#151d33';
            });
        }
        chart.update('none'); // Update without animation to prevent flashes
    });
}

// ─── Scroll to Top Logic ─────────────────────────────────────
function initScrollToTop() {
    const btn = document.getElementById('scroll-to-top');
    
    window.addEventListener('scroll', () => {
        if (window.scrollY > 400) {
            btn.classList.add('visible');
        } else {
            btn.classList.remove('visible');
        }
    });

    btn.addEventListener('click', () => {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
}

// ─── Export CSV Logic ────────────────────────────────────────
function exportFilteredData() {
    if (filteredData.length === 0) {
        alert('No data to export.');
        return;
    }

    // Define columns to export
    const headers = ['Order ID', 'Order Date', 'Customer Name', 'Segment', 'Country', 'City', 'State', 'Region', 'Product ID', 'Category', 'Sub-Category', 'Product Name', 'Sales', 'Quantity', 'Discount', 'Profit'];
    
    let csvRows = [headers.join(',')];

    filteredData.forEach(row => {
        const values = headers.map(header => {
            let val = row[header];
            if (val === null || val === undefined) {
                val = '';
            } else {
                val = String(val);
            }
            // Escape double quotes and wrap in quotes if contains comma, quote, or newline
            val = val.replace(/"/g, '""');
            if (val.includes(',') || val.includes('"') || val.includes('\n') || val.includes('\r')) {
                val = `"${val}"`;
            }
            return val;
        });
        csvRows.push(values.join(','));
    });

    // Create BLOB and download link for clean file download (avoiding long URI issues)
    const csvContent = csvRows.join("\n");
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    
    // Get filter values for filename description
    const region = document.getElementById('filter-region').value || 'All';
    const category = document.getElementById('filter-category').value || 'All';
    const year = document.getElementById('filter-year').value || 'All';
    
    link.setAttribute("href", url);
    link.setAttribute("download", `sales_export_region_${region}_cat_${category}_year_${year}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

// Start
document.addEventListener('DOMContentLoaded', init);
