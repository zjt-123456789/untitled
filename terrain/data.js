/**
 * 全球地形分析工具 · 数据
 *
 * 数据来源参考:
 *   - NOAA / USGS / NASA SRTM (海拔)
 *   - World Atlas / CIA World Factbook (面积)
 *   - 各国地理调查局 (山脉、河流)
 *
 * 注: 部分数据为公开常识或经过四舍五入,请勿用于精确科研用途。
 */

// ============== 七大洲数据 ==============
const CONTINENTS = [
  { name: '亚洲',     area: 4458, areaPct: 29.8, avgElev: 960,  highest: '珠穆朗玛峰 8,848.86 m',     lowest: '死海 -430 m' },
  { name: '非洲',     area: 3022, areaPct: 20.3, avgElev: 750,  highest: '乞力马扎罗山 5,895 m',       lowest: '阿萨勒湖 -155 m' },
  { name: '北美洲',   area: 2421, areaPct: 16.2, avgElev: 720,  highest: '迪纳利峰 6,190 m',           lowest: '死亡谷 -86 m' },
  { name: '南美洲',   area: 1784, areaPct: 12.0, avgElev: 590,  highest: '阿空加瓜山 6,961 m',         lowest: '巴尔德斯半岛 -40 m' },
  { name: '南极洲',   area: 1396, areaPct:  9.4, avgElev: 2300, highest: '文森山 4,892 m',             lowest: '本特利冰下沟 -2,555 m' },
  { name: '欧洲',     area: 1018, areaPct:  6.8, avgElev: 340,  highest: '厄尔布鲁士峰 5,642 m',       lowest: '里海 -28 m' },
  { name: '大洋洲',   area:  858, areaPct:  5.7, avgElev: 340,  highest: '查亚峰 4,884 m',             lowest: '艾尔湖 -15 m' },
];

// ============== 七大洲最高峰(用于 3D 地球标记) ==============
const SEVEN_SUMMITS = [
  { name: '珠穆朗玛峰',     elev: 8848.86, lat:  27.9881, lng:  86.9250, continent: '亚洲',     country: '尼泊尔/中国' },
  { name: '阿空加瓜山',     elev: 6961,    lat: -32.6533, lng: -70.0109, continent: '南美洲',   country: '阿根廷' },
  { name: '迪纳利峰',       elev: 6190,    lat:  63.0692, lng:-151.0070, continent: '北美洲',   country: '美国' },
  { name: '乞力马扎罗山',   elev: 5895,    lat:  -3.0758, lng:  37.3533, continent: '非洲',     country: '坦桑尼亚' },
  { name: '厄尔布鲁士峰',   elev: 5642,    lat:  43.3550, lng:  42.4392, continent: '欧洲',     country: '俄罗斯' },
  { name: '文森山',         elev: 4892,    lat: -78.5254, lng: -85.6171, continent: '南极洲',   country: '南极洲' },
  { name: '查亚峰',         elev: 4884,    lat:  -4.0833, lng: 137.1833, continent: '大洋洲',   country: '印度尼西亚' },
];

// 加上几个重要的喜马拉雅高峰让标记更丰富
const EXTRA_PEAKS = [
  { name: '乔戈里峰 K2',    elev: 8611, lat: 35.8825, lng: 76.5133, continent: '亚洲',  country: '巴基斯坦/中国' },
  { name: '干城章嘉峰',     elev: 8586, lat: 27.7025, lng: 88.1475, continent: '亚洲',  country: '尼泊尔/印度' },
  { name: '马特洪峰',       elev: 4478, lat: 45.9763, lng:  7.6586, continent: '欧洲',  country: '瑞士/意大利' },
];

const ALL_PEAK_MARKERS = [...SEVEN_SUMMITS, ...EXTRA_PEAKS];

// ============== 世界十大高峰 ==============
const TOP_PEAKS = [
  { name: '珠穆朗玛峰',     elev: 8848.86, range: '喜马拉雅' },
  { name: '乔戈里峰 (K2)',  elev: 8611,    range: '喀喇昆仑' },
  { name: '干城章嘉峰',     elev: 8586,    range: '喜马拉雅' },
  { name: '洛子峰',         elev: 8516,    range: '喜马拉雅' },
  { name: '马卡鲁峰',       elev: 8485,    range: '喜马拉雅' },
  { name: '卓奥友峰',       elev: 8188,    range: '喜马拉雅' },
  { name: '道拉吉里峰',     elev: 8167,    range: '喜马拉雅' },
  { name: '马纳斯卢峰',     elev: 8163,    range: '喜马拉雅' },
  { name: '南迦帕尔巴特峰', elev: 8126,    range: '喜马拉雅' },
  { name: '安纳普尔纳峰',   elev: 8091,    range: '喜马拉雅' },
];

// ============== 主要山脉(长度,公里) ==============
const MOUNTAIN_RANGES = [
  { name: '安第斯山脉',     length: 7000,  region: '南美洲' },
  { name: '落基山脉',       length: 4830,  region: '北美洲' },
  { name: '大分水岭',       length: 3500,  region: '大洋洲' },
  { name: '横断山脉',       length: 1400,  region: '亚洲'   },
  { name: '喜马拉雅山脉',   length: 2400,  region: '亚洲'   },
  { name: '乌拉尔山脉',     length: 2500,  region: '欧亚'   },
  { name: '阿特拉斯山脉',   length: 2500,  region: '非洲'   },
  { name: '阿巴拉契亚',     length: 2400,  region: '北美洲' },
  { name: '阿尔卑斯山脉',   length: 1200,  region: '欧洲'   },
  { name: '高加索山脉',     length: 1100,  region: '欧亚'   },
];

// ============== 世界十大长河(km) ==============
const RIVERS = [
  { name: '尼罗河',     length: 6650, basin: '非洲'   },
  { name: '亚马逊河',   length: 6400, basin: '南美洲' },
  { name: '长江',       length: 6300, basin: '亚洲'   },
  { name: '密西西比河', length: 6275, basin: '北美洲' },
  { name: '叶尼塞河',   length: 5539, basin: '亚洲'   },
  { name: '黄河',       length: 5464, basin: '亚洲'   },
  { name: '鄂毕河',     length: 5410, basin: '亚洲'   },
  { name: '拉普拉塔河', length: 4880, basin: '南美洲' },
  { name: '刚果河',     length: 4700, basin: '非洲'   },
  { name: '阿穆尔河',   length: 4444, basin: '亚洲'   },
];

// ============== 世界十大湖泊(面积 km²) ==============
const LAKES = [
  { name: '里海',         area: 371000, type: '咸水', region: '欧亚' },
  { name: '苏必利尔湖',   area:  82100, type: '淡水', region: '北美' },
  { name: '维多利亚湖',   area:  68800, type: '淡水', region: '非洲' },
  { name: '休伦湖',       area:  59600, type: '淡水', region: '北美' },
  { name: '密歇根湖',     area:  58000, type: '淡水', region: '北美' },
  { name: '坦噶尼喀湖',   area:  32900, type: '淡水', region: '非洲' },
  { name: '贝加尔湖',     area:  31500, type: '淡水', region: '亚洲' },
  { name: '大熊湖',       area:  31000, type: '淡水', region: '北美' },
  { name: '马拉维湖',     area:  29500, type: '淡水', region: '非洲' },
  { name: '大奴湖',       area:  28570, type: '淡水', region: '北美' },
];

// ============== 主要沙漠(面积,万 km²) ==============
const DESERTS = [
  { name: '撒哈拉沙漠',     area: 920, region: '北非'   },
  { name: '阿拉伯沙漠',     area: 233, region: '中东'   },
  { name: '戈壁沙漠',       area: 130, region: '中亚'   },
  { name: '卡拉哈里沙漠',   area:  90, region: '南非'   },
  { name: '巴塔哥尼亚',     area:  67, region: '南美'   },
  { name: '大维多利亚',     area:  65, region: '澳大利亚' },
  { name: '叙利亚沙漠',     area:  50, region: '中东'   },
  { name: '大盆地沙漠',     area:  49, region: '北美'   },
  { name: '奇瓦瓦沙漠',     area:  45, region: '北美'   },
  { name: '塔克拉玛干',     area:  34, region: '中亚'   },
];

// ============== 全球海拔分布(测高曲线 / Hypsometric data) ==============
// 数据来源:常用的地球测高曲线公开数据,占地球总表面积百分比
const ELEVATION_DIST = [
  { range: '> 5,000 m',         pct: 0.4,  label: '高山', color: '#d4b896' },
  { range: '3,000 - 5,000 m',   pct: 1.1,  label: '高原', color: '#a88654' },
  { range: '1,000 - 3,000 m',   pct: 7.5,  label: '丘陵山地', color: '#8b6f47' },
  { range: '200 - 1,000 m',     pct: 12.5, label: '低山高地', color: '#6a994e' },
  { range: '0 - 200 m',         pct: 7.7,  label: '平原沿海', color: '#a7c957' },
  { range: '0 - -200 m',        pct: 8.5,  label: '大陆架', color: '#61a5c2' },
  { range: '-200 - -3,000 m',   pct: 4.4,  label: '大陆坡', color: '#2c7da0' },
  { range: '-3,000 - -6,000 m', pct: 53.0, label: '深海平原', color: '#014f86' },
  { range: '< -6,000 m',        pct: 4.9,  label: '海沟', color: '#012a4a' },
];

// ============== 主要构造板块 ==============
const PLATES = [
  { name: '太平洋板块',     type: '海洋', desc: '最大板块,环太平洋火山地震带形成主因。' },
  { name: '北美板块',       type: '大陆', desc: '与太平洋板块在加州交界,圣安德烈斯断层著名。' },
  { name: '欧亚板块',       type: '大陆', desc: '与印度板块碰撞形成喜马拉雅,与非洲板块挤压形成阿尔卑斯。' },
  { name: '非洲板块',       type: '大陆', desc: '东非大裂谷正在将其分裂,长期可能形成新大洋。' },
  { name: '南美板块',       type: '大陆', desc: '与纳斯卡板块俯冲形成安第斯山脉。' },
  { name: '南极板块',       type: '大陆', desc: '几乎完全被海洋板块包围。' },
  { name: '印度-澳大利亚',  type: '混合', desc: '印度次大陆与亚洲碰撞,造就世界屋脊。' },
  { name: '纳斯卡板块',     type: '海洋', desc: '俯冲于南美板块下方,智利地震多发区。' },
  { name: '科科斯板块',     type: '海洋', desc: '位于中美洲西侧,墨西哥地震主要诱因。' },
  { name: '加勒比板块',     type: '混合', desc: '海地、波多黎各地震活动频繁。' },
  { name: '菲律宾板块',     type: '海洋', desc: '与欧亚板块和太平洋板块交界,日本火山带源头。' },
  { name: '阿拉伯板块',     type: '大陆', desc: '与欧亚板块碰撞推升扎格罗斯山脉。' },
];
