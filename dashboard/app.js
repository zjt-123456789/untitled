/**
 * 全球局势仪表盘 · 渲染逻辑
 */

// ============== 通用主题 ==============
const COLORS = {
  text: '#e8eaf0',
  mute: '#8a93a8',
  border: '#1f2942',
  accent: '#4f7cff',
  danger: '#ff6b6b',
  success: '#51cf66',
  warning: '#ffd43b',
  purple: '#a78bfa',
  cyan: '#22d3ee',
  bgElev: '#131a2c',
};

const SERIES_COLORS = [
  COLORS.accent, COLORS.warning, COLORS.cyan,
  COLORS.success, COLORS.purple, COLORS.danger,
];

const baseTooltip = {
  backgroundColor: 'rgba(15, 22, 40, 0.95)',
  borderColor: COLORS.border,
  borderWidth: 1,
  textStyle: { color: COLORS.text, fontSize: 12 },
  extraCssText: 'box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5); border-radius: 8px;',
};

const baseGrid = { left: 50, right: 20, top: 30, bottom: 40, containLabel: true };

const axisCommon = {
  axisLine: { lineStyle: { color: COLORS.border } },
  axisTick: { show: false },
  axisLabel: { color: COLORS.mute, fontSize: 11 },
  splitLine: { lineStyle: { color: COLORS.border, type: 'dashed' } },
};

// ============== 时间显示 ==============
function updateTime() {
  const now = new Date();
  const opts = { year: 'numeric', month: '2-digit', day: '2-digit',
                 hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false };
  document.getElementById('currentTime').textContent =
    now.toLocaleString('zh-CN', opts);
}
setInterval(updateTime, 1000);
updateTime();

// ============== KPI 卡片 ==============
function renderKPIs() {
  const html = KPIS.map((k, i) => `
    <div class="card kpi">
      <div class="kpi-label">${k.label}</div>
      <div class="kpi-value">${k.value}<span style="font-size:12px;color:var(--text-mute);font-weight:400;margin-left:4px;">${k.unit}</span></div>
      <div class="kpi-change ${k.trend}">
        ${k.trend === 'up' ? '▲' : k.trend === 'down' ? '▼' : '·'} ${k.change} (${k.changePct})
      </div>
      <div class="kpi-spark" id="spark${i}"></div>
    </div>
  `).join('');
  document.getElementById('kpiRow').innerHTML = html;

  // 渲染迷你 sparkline
  KPIS.forEach((k, i) => {
    const dom = document.getElementById('spark' + i);
    const chart = echarts.init(dom);
    const color = k.trend === 'up' ? COLORS.success
                : k.trend === 'down' ? COLORS.danger
                : COLORS.accent;
    chart.setOption({
      grid: { left: 0, right: 0, top: 2, bottom: 2 },
      xAxis: { type: 'category', show: false, data: k.spark.map((_, i) => i) },
      yAxis: { type: 'value', show: false, scale: true },
      series: [{
        type: 'line',
        data: k.spark,
        smooth: true,
        showSymbol: false,
        lineStyle: { color, width: 2 },
        areaStyle: {
          color: {
            type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: color + '50' },
              { offset: 1, color: color + '00' },
            ],
          },
        },
      }],
    });
    window.addEventListener('resize', () => chart.resize());
  });
}

// ============== 世界地图 ==============
async function renderWorldMap() {
  const dom = document.getElementById('worldMap');
  const chart = echarts.init(dom);

  // 加载世界地图 GeoJSON
  let geoJson;
  try {
    const res = await fetch('https://echarts.apache.org/examples/data/asset/geo/world.json');
    geoJson = await res.json();
  } catch (e) {
    dom.innerHTML = '<div style="color:#8a93a8;text-align:center;padding:40px;">' +
      '⚠ 地图数据加载失败，请检查网络连接<br><span style="font-size:12px;">' +
      '可改用本地 GeoJSON 文件</span></div>';
    return;
  }

  echarts.registerMap('world', geoJson);

  const sevColor = { high: COLORS.danger, med: COLORS.warning, low: COLORS.success };
  const sevSize  = { high: 22, med: 16, low: 12 };
  const sevText  = { high: '高风险', med: '中风险', low: '低风险' };

  const points = HOTSPOTS.map(h => ({
    name: h.name,
    value: [...h.coords, h.severity],
    itemStyle: { color: sevColor[h.severity] },
    symbolSize: sevSize[h.severity],
    desc: h.desc,
    sev: sevText[h.severity],
  }));

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      ...baseTooltip,
      formatter: p => {
        if (p.componentSubType === 'effectScatter' || p.componentSubType === 'scatter') {
          return `<div style="font-weight:600;margin-bottom:6px;">${p.name}</div>
                  <div style="color:${p.color};font-size:11px;margin-bottom:4px;">● ${p.data.sev}</div>
                  <div style="color:${COLORS.mute};max-width:240px;white-space:normal;line-height:1.5;">${p.data.desc}</div>`;
        }
        return p.name;
      },
    },
    geo: {
      map: 'world',
      roam: true,
      zoom: 1.2,
      center: [30, 25],
      itemStyle: {
        areaColor: '#1a2238',
        borderColor: '#2a3654',
        borderWidth: 0.5,
      },
      emphasis: {
        itemStyle: { areaColor: '#2a3654' },
        label: { show: false },
      },
      scaleLimit: { min: 0.8, max: 4 },
    },
    series: [{
      type: 'effectScatter',
      coordinateSystem: 'geo',
      data: points,
      rippleEffect: { brushType: 'stroke', scale: 3 },
      hoverAnimation: true,
      label: {
        show: true,
        position: 'right',
        formatter: '{b}',
        color: COLORS.text,
        fontSize: 10,
        textBorderColor: '#0a0e1a',
        textBorderWidth: 2,
      },
    }],
  });

  window.addEventListener('resize', () => chart.resize());

  // 同步渲染热点列表
  renderHotspotList();
}

// ============== 热点列表 ==============
function renderHotspotList() {
  const sevText = { high: '高风险', med: '中风险', low: '低风险' };
  const html = HOTSPOTS.map(h => `
    <div class="hotspot-item sev-${h.severity}">
      <div class="hotspot-region">
        <span>${h.name}</span>
        <span class="hotspot-tag tag-${h.severity}">${sevText[h.severity]}</span>
      </div>
      <div class="hotspot-desc">${h.desc}</div>
    </div>
  `).join('');
  document.getElementById('hotspotList').innerHTML = html;
  document.getElementById('hotspotCount').textContent =
    `共 ${HOTSPOTS.length} 个热点`;
}

// ============== 大宗商品趋势 ==============
function renderCommodity() {
  const chart = echarts.init(document.getElementById('commodityChart'));
  chart.setOption({
    color: SERIES_COLORS,
    tooltip: { ...baseTooltip, trigger: 'axis' },
    legend: {
      textStyle: { color: COLORS.mute, fontSize: 11 },
      icon: 'roundRect',
      itemWidth: 12, itemHeight: 6,
      top: 0,
    },
    grid: { ...baseGrid, top: 40 },
    xAxis: { type: 'category', data: COMMODITY.months, ...axisCommon, boundaryGap: false },
    yAxis: { type: 'value', ...axisCommon, scale: true },
    series: COMMODITY.series.map(s => ({
      name: s.name,
      type: 'line',
      data: s.data,
      smooth: true,
      symbol: 'circle',
      symbolSize: 4,
      lineStyle: { width: 2 },
    })),
  });
  window.addEventListener('resize', () => chart.resize());
}

// ============== 货币强度 ==============
function renderCurrency() {
  const chart = echarts.init(document.getElementById('currencyChart'));
  const sorted = [...CURRENCY].sort((a, b) => a.value - b.value);
  chart.setOption({
    tooltip: {
      ...baseTooltip, trigger: 'axis', axisPointer: { type: 'shadow' },
      formatter: p => {
        const item = p[0];
        const sign = item.value > 0 ? '+' : '';
        return `<div style="font-weight:600;">${item.name}</div>
                <div style="color:${item.color};margin-top:4px;">${sign}${item.value}%</div>`;
      },
    },
    grid: { ...baseGrid, left: 100 },
    xAxis: { type: 'value', ...axisCommon },
    yAxis: { type: 'category', data: sorted.map(c => c.name), ...axisCommon },
    series: [{
      type: 'bar',
      data: sorted.map(c => ({
        value: c.value,
        itemStyle: { color: c.value >= 0 ? COLORS.success : COLORS.danger },
      })),
      label: {
        show: true,
        position: 'right',
        color: COLORS.text,
        fontSize: 11,
        formatter: ({ value }) => (value > 0 ? '+' : '') + value + '%',
      },
      barWidth: 14,
    }],
  });
  window.addEventListener('resize', () => chart.resize());
}

// ============== GDP 增速 ==============
function renderGDP() {
  const chart = echarts.init(document.getElementById('gdpChart'));
  chart.setOption({
    color: SERIES_COLORS,
    tooltip: { ...baseTooltip, trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: {
      textStyle: { color: COLORS.mute, fontSize: 11 },
      top: 0,
      icon: 'roundRect',
      itemWidth: 12, itemHeight: 6,
    },
    grid: { ...baseGrid, top: 40 },
    xAxis: { type: 'category', data: GDP.countries, ...axisCommon },
    yAxis: { type: 'value', ...axisCommon, axisLabel: { ...axisCommon.axisLabel, formatter: '{value}%' } },
    series: GDP.series.map(s => ({
      name: s.name,
      type: 'bar',
      data: s.data,
      barGap: '20%',
      itemStyle: { borderRadius: [3, 3, 0, 0] },
    })),
  });
  window.addEventListener('resize', () => chart.resize());
}

// ============== 国防开支 ==============
function renderDefense() {
  const chart = echarts.init(document.getElementById('defenseChart'));
  const sorted = [...DEFENSE].sort((a, b) => a.value - b.value);
  chart.setOption({
    tooltip: {
      ...baseTooltip, trigger: 'axis', axisPointer: { type: 'shadow' },
      formatter: p => {
        const item = p[0];
        return `<div style="font-weight:600;">${item.name}</div>
                <div style="color:${COLORS.warning};margin-top:4px;">$${item.value} 十亿</div>`;
      },
    },
    grid: { ...baseGrid, left: 80 },
    xAxis: { type: 'value', ...axisCommon, axisLabel: { ...axisCommon.axisLabel, formatter: '${value}B' } },
    yAxis: { type: 'category', data: sorted.map(d => d.name), ...axisCommon },
    series: [{
      type: 'bar',
      data: sorted.map(d => d.value),
      itemStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
          colorStops: [
            { offset: 0, color: COLORS.warning + '30' },
            { offset: 1, color: COLORS.warning },
          ],
        },
        borderRadius: [0, 3, 3, 0],
      },
      label: {
        show: true,
        position: 'right',
        color: COLORS.text,
        fontSize: 11,
        formatter: '${c}B',
      },
      barWidth: 14,
    }],
  });
  window.addEventListener('resize', () => chart.resize());
}

// ============== 时间线 ==============
function renderTimeline() {
  const html = TIMELINE.map(t => `
    <div class="timeline-item ${t.level}">
      <div class="timeline-date">${t.date}</div>
      <div class="timeline-title">${t.title}</div>
      <div class="timeline-desc">${t.desc}</div>
    </div>
  `).join('');
  document.getElementById('timeline').innerHTML = html;
}

// ============== 事件流 ==============
function renderFeed() {
  const html = FEED.map(f => `
    <div class="feed-item">
      <div class="feed-meta">
        <span class="feed-cat cat-${f.cat}">${f.label}</span>
        <span>${f.time}</span>
      </div>
      <div class="feed-title">${f.title}</div>
    </div>
  `).join('');
  document.getElementById('feed').innerHTML = html;
}

// ============== 初始化 ==============
document.addEventListener('DOMContentLoaded', () => {
  renderKPIs();
  renderWorldMap();
  renderCommodity();
  renderCurrency();
  renderGDP();
  renderDefense();
  renderTimeline();
  renderFeed();
});
