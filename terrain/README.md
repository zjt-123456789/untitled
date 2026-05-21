# 全球地形分析工具

一个交互式的全球地形可视化工具,以 3D 地球仪为核心,辅以多个地形数据维度的图表分析。

## 功能模块

### 🌍 3D 交互式地球仪
- 真实地形贴图 (NASA Blue Marble + 地形高度图)
- 凹凸贴图模拟山脉起伏
- 大气辉光着色器
- 自动旋转 / 鼠标拖拽 / 滚轮缩放
- 标注**七大洲最高峰**(及部分喜马拉雅高峰),鼠标悬停查看详情

### 📊 地形数据图表
| 模块 | 内容 |
|---|---|
| 顶部 KPI | 陆地/海洋面积、平均海拔、最深点、冰川覆盖等核心指标 |
| 大洲概况 | 七大洲面积饼图 + 平均海拔横向条 |
| 测高曲线 | 全球地表海拔/海深分布,标注海平面 |
| 世界十大高峰 | 喜马拉雅 / 喀喇昆仑 8000m 级山峰 |
| 主要山脉 | 长度对比(安第斯、落基、喜马拉雅等) |
| 世界十大长河 | 尼罗河、亚马逊、长江等 |
| 世界十大湖泊 | 对数轴显示(里海至大奴湖跨度大),咸/淡水颜色区分 |
| 主要沙漠 | 撒哈拉、阿拉伯、戈壁等面积对比 |
| 板块构造 | 12 个主要构造板块及其特征说明 |

## 文件结构

```
terrain/
├── index.html   # 页面骨架 + 引入 importmap
├── style.css    # 全部样式 (地形主题色)
├── data.js      # 地形数据 (大洲、山脉、河流等)
├── app.js       # Three.js 地球 + ECharts 图表逻辑
└── README.md
```

## 本地预览

由于使用了 ES Modules + Import Map(Three.js 推荐方式),**不能直接 `file://` 打开**,需要起一个本地静态服务:

```bash
# 方式 1: Python (推荐,无需额外安装)
cd terrain
python3 -m http.server 8080

# 方式 2: Node
npx serve .

# 方式 3: VSCode Live Server 插件
```

然后访问 http://localhost:8080

## 部署

最简方式是 GitHub Pages:

1. 在 repo `Settings → Pages` 启用 Pages
2. Source 选择当前分支根目录
3. 访问 `https://<owner>.github.io/<repo>/terrain/`

## 关键技术

- **Three.js (r160)** — 3D 地球渲染
- **ECharts 5** — 所有 2D 图表
- **NASA Blue Marble** 贴图 (通过 three-globe CDN 镜像)

## 数据说明

`data.js` 中的所有数据均来自公开地理资料(World Atlas、CIA Factbook、维基百科地理条目等),
做了适度四舍五入,**不适合用于精确科研用途**,仅用于科普和可视化演示。

如需接入实时/精确数据,可考虑:
- **海拔/地形栅格**: NASA SRTM、ASTER GDEM、ETOPO1
- **板块边界**: USGS Plate Boundaries 数据集
- **地震实时数据**: USGS Earthquake API
- **气候带**: Köppen Climate Classification 数据

## 自定义扩展建议

- 在地球上叠加**实时地震点** (USGS API)
- 添加**洋流 / 风场**动画 (用 GeoJSON + Three.js 线条)
- 增加**横截面剖面图** (沿一条经度的海拔曲线)
- 切换**不同贴图**(夜间灯光、植被、温度)
- 加入**国境线 / 主要城市**叠加层

## 免责声明

本工具数据均为公开常识量级,仅供学习和可视化参考。
