# 全球局势分析仪表盘

一个基于 ECharts 的单页可视化仪表盘，用于追踪全球地缘、经济、能源等关键指标。

## 功能模块

- **顶部 KPI 卡片** — Brent 原油、黄金、美元指数、VIX、比特币、波罗的海干散货指数,带迷你走势图
- **全球地缘热点地图** — 在世界地图上以风险等级标注热点区域,鼠标悬停查看详情
- **大宗商品趋势** — 原油 / 黄金 / 天然气 / 铜 / 小麦 多商品归一化对比
- **主要货币强度** — 主要货币 YTD 相对美元变化
- **主要经济体 GDP 增速** — 美中欧日印等多年度增速对比
- **全球军费 TOP 10** — SIPRI 数据风格的国防开支排名
- **重要事件时间线** — 近 12 个月地缘 / 经济关键事件
- **实时事件流** — 综合多类别(能源 / 地缘 / 经济 / 科技)的事件列表

## 文件结构

```
dashboard/
├── index.html   # 页面结构 + 样式
├── app.js       # 图表渲染逻辑
├── data.js      # 数据(目前为示例数据)
└── README.md
```

## 本地预览

直接用浏览器打开 `index.html` 即可。

> **注意：** 世界地图 GeoJSON 从 `echarts.apache.org` 加载,需要网络连接。
> 如果断网或加载失败,可下载 [world.json](https://echarts.apache.org/examples/data/asset/geo/world.json) 到本地,
> 在 `app.js` 中改为 `fetch('./world.json')`。

## 部署

最简单的方式是使用 GitHub Pages：

1. 在 repo 的 `Settings → Pages` 中启用 Pages
2. 设置 Source 为 `main` 分支的根目录
3. 访问 `https://<owner>.github.io/<repo>/dashboard/`

## 接入真实数据

`data.js` 中的所有数据当前都是**示例值**,生产使用时应接入真实数据源:

| 模块 | 推荐数据源 |
|---|---|
| 大宗商品 / 汇率 / 股指 | Yahoo Finance, Alpha Vantage, Investing.com API |
| 经济数据 (GDP / CPI / PMI) | World Bank API, IMF DataMapper, Trading Economics |
| 地缘冲突 | ACLED, GDELT, UCDP |
| 国防开支 | SIPRI Military Expenditure Database |
| 实时新闻 | NewsAPI, GDELT GKG, Reuters API |

建议做法:
- 增加一层后端服务(Node / Python)定时拉取并缓存数据
- 前端通过 `fetch('/api/kpi')` 等接口获取
- 重要变化通过 WebSocket 推送

## 免责声明

本仪表盘所有数据均为示意性数据,仅供界面演示与分析参考,**不构成任何投资、决策或政治判断建议**。
