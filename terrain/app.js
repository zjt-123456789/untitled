/**
 * 全球地形分析工具 · 渲染逻辑
 *
 * 包含:
 *   1. Three.js 3D 地球(贴图、凹凸、光照、自动旋转、山峰标记)
 *   2. ECharts 图表(海拔分布、山峰、河流、湖泊、沙漠等)
 *   3. DOM 列表(大洲、板块)
 */

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// =============================================================
//  通用主题
// =============================================================
const THEME = {
  text:   '#e8eaf0',
  mute:   '#8a93a8',
  border: '#232c47',
  accent: '#4f7cff',
  ocean:  '#2c7da0',
  deep:   '#014f86',
  land:   '#6a994e',
  mountain: '#8b6f47',
  peak:   '#d4b896',
  desert: '#e8a87c',
  ice:    '#cbe2f0',
  danger: '#ff6b6b',
  warning:'#ffd43b',
  purple: '#a78bfa',
};

const baseTooltip = {
  backgroundColor: 'rgba(15, 22, 40, 0.95)',
  borderColor: THEME.border,
  borderWidth: 1,
  textStyle: { color: THEME.text, fontSize: 12 },
  extraCssText: 'box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5); border-radius: 8px;',
};

const axisCommon = {
  axisLine: { lineStyle: { color: THEME.border } },
  axisTick: { show: false },
  axisLabel: { color: THEME.mute, fontSize: 11 },
  splitLine: { lineStyle: { color: THEME.border, type: 'dashed' } },
};

const baseGrid = { left: 50, right: 30, top: 30, bottom: 40, containLabel: true };

// =============================================================
//  3D 地球
// =============================================================

// 贴图来源:three-globe 自带的 NASA Blue Marble + 地形高度图
// 使用 jsdelivr CDN 镜像,稳定可访问
const TEX = {
  color: 'https://cdn.jsdelivr.net/npm/three-globe@2.31.1/example/img/earth-blue-marble.jpg',
  bump:  'https://cdn.jsdelivr.net/npm/three-globe@2.31.1/example/img/earth-topology.png',
  spec:  'https://cdn.jsdelivr.net/npm/three-globe@2.31.1/example/img/earth-water.png',
};

let globeState = null;

function latLngToVec3(lat, lng, radius) {
  const phi   = (90 - lat) * Math.PI / 180;
  const theta = (lng + 180) * Math.PI / 180;
  return new THREE.Vector3(
    -radius * Math.sin(phi) * Math.cos(theta),
     radius * Math.cos(phi),
     radius * Math.sin(phi) * Math.sin(theta),
  );
}

function createStars() {
  const geo = new THREE.BufferGeometry();
  const count = 1500;
  const pos = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    const r = 50 + Math.random() * 100;
    const theta = Math.random() * Math.PI * 2;
    const phi   = Math.acos(2 * Math.random() - 1);
    pos[i*3]   = r * Math.sin(phi) * Math.cos(theta);
    pos[i*3+1] = r * Math.sin(phi) * Math.sin(theta);
    pos[i*3+2] = r * Math.cos(phi);
  }
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.PointsMaterial({
    color: 0xffffff, size: 0.35, transparent: true, opacity: 0.7,
    sizeAttenuation: true,
  });
  return new THREE.Points(geo, mat);
}

function initGlobe() {
  const container = document.getElementById('globeCanvas');
  const loaderEl  = document.getElementById('globeLoader');
  const W = container.clientWidth, H = container.clientHeight;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 1000);
  camera.position.set(0, 0.4, 3);

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setSize(W, H);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  // 灯光
  scene.add(new THREE.AmbientLight(0xbbccff, 0.45));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(5, 3, 5);
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0x6688cc, 0.4);
  fill.position.set(-4, 2, -3);
  scene.add(fill);

  // 星空
  scene.add(createStars());

  // 地球材质
  const loader = new THREE.TextureLoader();
  loader.crossOrigin = 'anonymous';

  let texLoaded = 0;
  const onTexLoad = () => {
    texLoaded++;
    if (texLoaded >= 2 && loaderEl) loaderEl.classList.add('hidden');
  };
  const onTexError = () => {
    if (loaderEl) {
      loaderEl.innerHTML =
        '<div style="color:#ff6b6b;text-align:center;">' +
        '⚠ 地形贴图加载失败<br>' +
        '<span style="font-size:11px;color:#8a93a8;">' +
        '请检查网络是否能访问 cdn.jsdelivr.net</span></div>';
    }
  };

  const colorTex = loader.load(TEX.color, onTexLoad, undefined, onTexError);
  const bumpTex  = loader.load(TEX.bump,  onTexLoad);
  const specTex  = loader.load(TEX.spec,  onTexLoad);

  if (THREE.SRGBColorSpace) colorTex.colorSpace = THREE.SRGBColorSpace;

  const earthMat = new THREE.MeshPhongMaterial({
    map: colorTex,
    bumpMap: bumpTex,
    bumpScale: 0.025,
    specularMap: specTex,
    specular: new THREE.Color(0x4488aa),
    shininess: 18,
  });

  const earth = new THREE.Mesh(
    new THREE.SphereGeometry(1, 96, 96),
    earthMat,
  );
  scene.add(earth);

  // 大气辉光(背面渲染的较大半透明球)
  const atmoMat = new THREE.ShaderMaterial({
    transparent: true,
    side: THREE.BackSide,
    uniforms: {
      glowColor: { value: new THREE.Color(0x4f7cff) },
    },
    vertexShader: `
      varying vec3 vNormal;
      void main() {
        vNormal = normalize(normalMatrix * normal);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: `
      varying vec3 vNormal;
      uniform vec3 glowColor;
      void main() {
        float intensity = pow(0.65 - dot(vNormal, vec3(0.0, 0.0, 1.0)), 2.5);
        gl_FragColor = vec4(glowColor, 1.0) * intensity;
      }`,
  });
  const atmo = new THREE.Mesh(new THREE.SphereGeometry(1.08, 64, 64), atmoMat);
  scene.add(atmo);

  // 山峰标记(可控制显示)
  const peaksGroup = new THREE.Group();
  ALL_PEAK_MARKERS.forEach(p => {
    const v = latLngToVec3(p.lat, p.lng, 1.005);

    // 小球点
    const dot = new THREE.Mesh(
      new THREE.SphereGeometry(0.013, 12, 12),
      new THREE.MeshBasicMaterial({ color: 0xff6b6b }),
    );
    dot.position.copy(v);
    dot.userData = p;

    // 上方的发光环
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(0.018, 0.024, 24),
      new THREE.MeshBasicMaterial({
        color: 0xff6b6b, transparent: true, opacity: 0.6, side: THREE.DoubleSide,
      }),
    );
    ring.position.copy(v);
    ring.lookAt(0, 0, 0);
    ring.userData = p;

    peaksGroup.add(dot, ring);
  });
  scene.add(peaksGroup);

  // 控制器
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.minDistance = 1.4;
  controls.maxDistance = 5;
  controls.enablePan = false;
  controls.autoRotate = true;
  controls.autoRotateSpeed = 0.35;

  // 鼠标悬停 → 显示山峰名称
  const tip = document.createElement('div');
  Object.assign(tip.style, {
    position: 'absolute', padding: '6px 10px', borderRadius: '6px',
    background: 'rgba(15, 22, 40, 0.95)', border: '1px solid #232c47',
    color: '#e8eaf0', fontSize: '12px', pointerEvents: 'none',
    transform: 'translate(-50%, -120%)', whiteSpace: 'nowrap',
    boxShadow: '0 4px 20px rgba(0, 0, 0, 0.5)',
    display: 'none', zIndex: 10,
  });
  container.appendChild(tip);

  const raycaster = new THREE.Raycaster();
  const mouse = new THREE.Vector2();

  container.addEventListener('mousemove', (ev) => {
    const rect = container.getBoundingClientRect();
    mouse.x = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
    mouse.y = -((ev.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(mouse, camera);
    const hits = raycaster.intersectObjects(peaksGroup.children, false);
    if (hits.length > 0 && peaksGroup.visible) {
      const p = hits[0].object.userData;
      tip.innerHTML =
        `<div style="font-weight:600;">${p.name}</div>` +
        `<div style="color:#8a93a8;font-size:11px;margin-top:2px;">` +
        `${p.continent} · ${p.country} · ${p.elev.toLocaleString()} m</div>`;
      tip.style.display = 'block';
      tip.style.left = (ev.clientX - rect.left) + 'px';
      tip.style.top  = (ev.clientY - rect.top) + 'px';
    } else {
      tip.style.display = 'none';
    }
  });

  container.addEventListener('mouseleave', () => {
    tip.style.display = 'none';
  });

  // Resize
  const onResize = () => {
    const w = container.clientWidth, h = container.clientHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  };
  window.addEventListener('resize', onResize);

  // 动画循环
  (function loop() {
    requestAnimationFrame(loop);
    controls.update();
    renderer.render(scene, camera);
  })();

  globeState = { scene, camera, controls, renderer, peaksGroup };

  // 控制按钮
  document.getElementById('btnRotate').addEventListener('click', (e) => {
    controls.autoRotate = !controls.autoRotate;
    e.currentTarget.classList.toggle('active', controls.autoRotate);
  });
  document.getElementById('btnReset').addEventListener('click', () => {
    camera.position.set(0, 0.4, 3);
    controls.target.set(0, 0, 0);
    controls.update();
  });
  document.getElementById('btnPeaks').addEventListener('click', (e) => {
    peaksGroup.visible = !peaksGroup.visible;
    e.currentTarget.classList.toggle('active', peaksGroup.visible);
  });
}

// =============================================================
//  ECharts 图表
// =============================================================

function renderContinentChart() {
  const chart = echarts.init(document.getElementById('continentChart'));
  const colors = [THEME.warning, THEME.danger, THEME.purple, THEME.land,
                  THEME.ice, THEME.accent, THEME.peak];
  chart.setOption({
    tooltip: {
      ...baseTooltip,
      formatter: p => `<div style="font-weight:600;">${p.name}</div>
        <div style="margin-top:4px;">面积: ${p.value.toLocaleString()} 万 km²</div>
        <div>占比: ${p.percent}%</div>`,
    },
    legend: {
      bottom: 0,
      textStyle: { color: THEME.mute, fontSize: 11 },
      icon: 'circle',
      itemWidth: 8, itemHeight: 8,
    },
    series: [{
      type: 'pie',
      radius: ['38%', '64%'],
      center: ['50%', '42%'],
      avoidLabelOverlap: true,
      itemStyle: { borderWidth: 2, borderColor: '#0f1424' },
      label: { color: THEME.text, fontSize: 11 },
      labelLine: { lineStyle: { color: THEME.border } },
      data: CONTINENTS.map((c, i) => ({
        name: c.name, value: c.area,
        itemStyle: { color: colors[i] },
      })),
    }],
  });
  window.addEventListener('resize', () => chart.resize());
}

function renderContinentList() {
  const max = Math.max(...CONTINENTS.map(c => c.avgElev));
  const html = CONTINENTS.map(c => `
    <div class="cont-item">
      <div class="cont-name">${c.name}</div>
      <div class="cont-bar-wrap">
        <div class="cont-bar" style="width:${(c.avgElev / max * 100).toFixed(1)}%"></div>
      </div>
      <div class="cont-elev">${c.avgElev} m</div>
    </div>
  `).join('');
  document.getElementById('continentList').innerHTML = html;
}

function renderElevChart() {
  const chart = echarts.init(document.getElementById('elevChart'));
  const data = ELEVATION_DIST;

  chart.setOption({
    tooltip: {
      ...baseTooltip, trigger: 'axis', axisPointer: { type: 'shadow' },
      formatter: p => {
        const d = data[p[0].dataIndex];
        return `<div style="font-weight:600;">${d.range}</div>
          <div style="color:${d.color};margin-top:4px;">${d.label}</div>
          <div>占地球表面 ${d.pct}%</div>`;
      },
    },
    grid: { ...baseGrid, top: 30, bottom: 70 },
    xAxis: {
      type: 'category',
      data: data.map(d => d.range),
      ...axisCommon,
      axisLabel: { ...axisCommon.axisLabel, rotate: 25 },
    },
    yAxis: {
      type: 'value',
      ...axisCommon,
      name: '占比 (%)',
      nameTextStyle: { color: THEME.mute, fontSize: 11 },
      axisLabel: { ...axisCommon.axisLabel, formatter: '{value}%' },
    },
    series: [{
      type: 'bar',
      data: data.map(d => ({
        value: d.pct,
        itemStyle: { color: d.color, borderRadius: [4, 4, 0, 0] },
      })),
      barWidth: '55%',
      label: {
        show: true, position: 'top',
        color: THEME.text, fontSize: 11,
        formatter: ({ value }) => value.toFixed(1) + '%',
      },
      markLine: {
        silent: true,
        symbol: 'none',
        lineStyle: { color: THEME.accent, type: 'dashed', width: 1 },
        label: { color: THEME.mute, fontSize: 10 },
        data: [{
          xAxis: 4.5,  // 海平面位置(0-200m 与 0至-200m 之间)
          label: { formatter: '海平面 ↕', position: 'middle' },
        }],
      },
    }],
  });
  window.addEventListener('resize', () => chart.resize());
}

function renderPeaksChart() {
  const chart = echarts.init(document.getElementById('peaksChart'));
  const sorted = [...TOP_PEAKS].sort((a, b) => a.elev - b.elev);
  chart.setOption({
    tooltip: {
      ...baseTooltip, trigger: 'axis', axisPointer: { type: 'shadow' },
      formatter: p => {
        const d = sorted[p[0].dataIndex];
        return `<div style="font-weight:600;">${d.name}</div>
          <div style="margin-top:4px;">${d.elev.toLocaleString()} m</div>
          <div style="color:${THEME.mute};">${d.range}山脉</div>`;
      },
    },
    grid: { ...baseGrid, left: 130 },
    xAxis: {
      type: 'value', ...axisCommon, min: 8000,
      axisLabel: { ...axisCommon.axisLabel, formatter: '{value} m' },
    },
    yAxis: { type: 'category', data: sorted.map(p => p.name), ...axisCommon },
    series: [{
      type: 'bar',
      data: sorted.map(p => p.elev),
      barWidth: 14,
      itemStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
          colorStops: [
            { offset: 0, color: THEME.mountain + '40' },
            { offset: 1, color: THEME.peak },
          ],
        },
        borderRadius: [0, 3, 3, 0],
      },
      label: {
        show: true, position: 'right',
        color: THEME.text, fontSize: 11,
        formatter: ({ value }) => value.toLocaleString() + ' m',
      },
    }],
  });
  window.addEventListener('resize', () => chart.resize());
}

function renderRangesChart() {
  const chart = echarts.init(document.getElementById('rangesChart'));
  const sorted = [...MOUNTAIN_RANGES].sort((a, b) => a.length - b.length);
  chart.setOption({
    tooltip: { ...baseTooltip, trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { ...baseGrid, left: 110 },
    xAxis: {
      type: 'value', ...axisCommon,
      axisLabel: { ...axisCommon.axisLabel, formatter: '{value} km' },
    },
    yAxis: { type: 'category', data: sorted.map(r => r.name), ...axisCommon },
    series: [{
      type: 'bar',
      data: sorted.map(r => r.length),
      barWidth: 14,
      itemStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
          colorStops: [
            { offset: 0, color: THEME.land + '40' },
            { offset: 1, color: THEME.land },
          ],
        },
        borderRadius: [0, 3, 3, 0],
      },
      label: {
        show: true, position: 'right',
        color: THEME.text, fontSize: 11,
        formatter: ({ value }) => value.toLocaleString() + ' km',
      },
    }],
  });
  window.addEventListener('resize', () => chart.resize());
}

function renderRiversChart() {
  const chart = echarts.init(document.getElementById('riversChart'));
  const sorted = [...RIVERS].sort((a, b) => a.length - b.length);
  chart.setOption({
    tooltip: { ...baseTooltip, trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { ...baseGrid, left: 110 },
    xAxis: {
      type: 'value', ...axisCommon, min: 4000,
      axisLabel: { ...axisCommon.axisLabel, formatter: '{value} km' },
    },
    yAxis: { type: 'category', data: sorted.map(r => r.name), ...axisCommon },
    series: [{
      type: 'bar',
      data: sorted.map(r => r.length),
      barWidth: 14,
      itemStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
          colorStops: [
            { offset: 0, color: THEME.deep },
            { offset: 1, color: THEME.ocean },
          ],
        },
        borderRadius: [0, 3, 3, 0],
      },
      label: {
        show: true, position: 'right',
        color: THEME.text, fontSize: 11,
        formatter: ({ value }) => value.toLocaleString() + ' km',
      },
    }],
  });
  window.addEventListener('resize', () => chart.resize());
}

function renderLakesChart() {
  const chart = echarts.init(document.getElementById('lakesChart'));
  const sorted = [...LAKES].sort((a, b) => a.area - b.area);
  chart.setOption({
    tooltip: {
      ...baseTooltip, trigger: 'axis', axisPointer: { type: 'shadow' },
      formatter: p => {
        const d = sorted[p[0].dataIndex];
        return `<div style="font-weight:600;">${d.name}</div>
          <div style="margin-top:4px;">面积: ${d.area.toLocaleString()} km²</div>
          <div style="color:${THEME.mute};">${d.type} · ${d.region}</div>`;
      },
    },
    grid: { ...baseGrid, left: 110 },
    xAxis: {
      type: 'log', ...axisCommon, min: 10000, max: 1000000,
      axisLabel: { ...axisCommon.axisLabel,
        formatter: v => v >= 100000 ? (v / 10000) + '万' : (v / 1000) + 'k' },
    },
    yAxis: { type: 'category', data: sorted.map(l => l.name), ...axisCommon },
    series: [{
      type: 'bar',
      data: sorted.map(l => ({
        value: l.area,
        itemStyle: {
          color: l.type === '咸水'
            ? { type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
                colorStops: [
                  { offset: 0, color: '#7a4e2e' },
                  { offset: 1, color: '#d97706' }] }
            : { type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
                colorStops: [
                  { offset: 0, color: THEME.deep },
                  { offset: 1, color: THEME.ocean }] },
          borderRadius: [0, 3, 3, 0],
        },
      })),
      barWidth: 14,
      label: {
        show: true, position: 'right',
        color: THEME.text, fontSize: 11,
        formatter: ({ value }) => (value / 1000).toFixed(0) + 'k km²',
      },
    }],
  });
  window.addEventListener('resize', () => chart.resize());
}

function renderDesertsChart() {
  const chart = echarts.init(document.getElementById('desertsChart'));
  const sorted = [...DESERTS].sort((a, b) => a.area - b.area);
  chart.setOption({
    tooltip: {
      ...baseTooltip, trigger: 'axis', axisPointer: { type: 'shadow' },
      formatter: p => {
        const d = sorted[p[0].dataIndex];
        return `<div style="font-weight:600;">${d.name}</div>
          <div style="margin-top:4px;">面积: ${d.area} 万 km²</div>
          <div style="color:${THEME.mute};">${d.region}</div>`;
      },
    },
    grid: { ...baseGrid, left: 110 },
    xAxis: {
      type: 'value', ...axisCommon,
      axisLabel: { ...axisCommon.axisLabel, formatter: '{value} 万' },
    },
    yAxis: { type: 'category', data: sorted.map(d => d.name), ...axisCommon },
    series: [{
      type: 'bar',
      data: sorted.map(d => d.area),
      barWidth: 14,
      itemStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
          colorStops: [
            { offset: 0, color: THEME.peak + '40' },
            { offset: 1, color: THEME.desert },
          ],
        },
        borderRadius: [0, 3, 3, 0],
      },
      label: {
        show: true, position: 'right',
        color: THEME.text, fontSize: 11,
        formatter: ({ value }) => value.toLocaleString() + ' 万',
      },
    }],
  });
  window.addEventListener('resize', () => chart.resize());
}

function renderPlatesList() {
  const html = PLATES.map(p => `
    <div class="plate-item">
      <div class="plate-name">
        <span>${p.name}</span>
        <span class="plate-tag">${p.type}</span>
      </div>
      <div class="plate-desc">${p.desc}</div>
    </div>
  `).join('');
  document.getElementById('platesList').innerHTML = html;
}

// =============================================================
//  初始化
// =============================================================
document.addEventListener('DOMContentLoaded', () => {
  initGlobe();
  renderContinentChart();
  renderContinentList();
  renderElevChart();
  renderPeaksChart();
  renderRangesChart();
  renderRiversChart();
  renderLakesChart();
  renderDesertsChart();
  renderPlatesList();
});
