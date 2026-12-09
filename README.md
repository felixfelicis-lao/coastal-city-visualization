# 滨海城市数据可视化

## 项目结构

项目采用 Python + Streamlit 构建页面，Plotly 绘制交互图表。启动、公共界面、天气业务、交通业务和数据分别管理。研究城市为湛江、北海、三亚、青岛、舟山、大连。

```text
计算机可视化/
├── run.py                         # PyCharm运行入口：启动本地Streamlit服务
├── app.py                         # 应用入口：初始化公共界面，切换天气/交通板块
├── requirements.txt               # Python依赖清单
├── README.md                      # 项目结构、文件职责、启动及数据说明（本文）
├── .gitignore                     # Git忽略规则：虚拟环境、IDE设置、Python缓存等
│
├── .streamlit/                    # Streamlit配置目录
│   └── config.toml                # 主题和界面配置
│
├── config/                        # 公共配置
│   ├── __init__.py                # 标记为Python包
│   └── settings.py                # 根目录、应用名称及每日数据路径配置
│
├── frontend/                      # 两个业务板块共用的前端
│   ├── __init__.py                # 标记为Python包
│   ├── layout.py                  # 页面初始化、侧边导航、标题与公共布局
│   ├── i18n.py                    # 中文化辅助及Plotly通用交互配置
│   └── styles/
│       └── dark.css               # 全局暗黑主题、导航与公共组件样式
│
├── modules/                       # 业务功能模块
│   ├── __init__.py                # 标记为Python包
│   ├── weather/                   # 天气与气候板块
│   │   ├── __init__.py            # 标记为Python包
│   │   ├── page.py                # 页面总编排：筛选、统计、图表、每日仪表、下载
│   │   ├── data_loader.py         # 统一加载入口，返回每日数据及其月度汇总
│   │   ├── daily_data.py          # 每日CSV读取、完整性校验和月度聚合
│   │   ├── analysis.py            # 城市/月筛选、加权均温、降水统计与城市摘要
│   │   ├── styles.css             # 天气模块局部紧凑排版，不影响交通页面
│   │   ├── constants.py           # 指标字段名、六城显示顺序与配色
│   │   ├── charts.py              # 气温折线、降水柱状图公共绘图逻辑
│   │   ├── explorer_panel.py      # 天气观测台下拉框及四种视图切换
│   │   ├── temperature_panel.py   # 气温轨迹：月均温折线、极值点与悬停信息
│   │   ├── rainfall_panel.py      # 降水节律：单城查看、多城柱状对比
│   │   ├── sunshine_panel.py      # 追光日历：日照热力图、统计口径切换与下载
│   │   ├── humidity_panel.py      # 空气湿润程度：月均湿度仪表与月均温对照
│   │   ├── instrument_panel.py    # 独立每日观测：城市/日历选择、三个横排仪表
│   │   └── holiday_panel.py       # 度假偏好筛选、城市卡片、可选月份及具体数据
│   │
│   └── traffic/                   # 交通与可达性板块
│       ├── __init__.py            # 标记为Python包
│       ├── page.py                # 页面、地图弧线、距离排名、箱线图及下载
│       ├── data_loader.py         # 读取本地城市目录和地图边界
│       ├── distance_analysis.py   # 球面直线距离算法、六城目的地及距离矩阵
│       ├── map_chart.py           # 中国地图底图、城市点、文字标签与地图比例
│       ├── styles.css             # 交通板块地图容器等局部样式
│       ├── README.md              # 交通模块维护与数据口径说明
│       └── assets/                # 交通静态资源
│           ├── cities.json        # 城市代表坐标、类别及来源信息
│           └── china_provinces.geojson # 中国省级边界几何
│
├── data/                          # 分析数据
│   └── weather/
│       ├── weather_daily_2025.csv  # 唯一天气运行数据源：六城2190条每日记录
│       ├── weather_monthly_2025.csv # 每日数据生成的72条月度核对记录，页面不读取
│       ├── data_manifest.json     # 来源URL、时间、模型、数量、原始文件校验值
│       ├── 数据说明.txt            # 字段、单位、统计方法和局限
│       └── daily_raw/             # 原始响应：每日气温/降水/日照及小时湿度
│           ├── 湛江.json          # 湛江原始响应、请求链接与获取时间
│           ├── 北海.json          # 北海原始响应、请求链接与获取时间
│           ├── 三亚.json          # 三亚原始响应、请求链接与获取时间
│           ├── 青岛.json          # 青岛原始响应、请求链接与获取时间
│           ├── 舟山.json          # 舟山原始响应、请求链接与获取时间
│           └── 大连.json          # 大连原始响应、请求链接与获取时间
│
├── tools/                         # 不随页面启动的独立维护工具
│   └── fetch_daily_weather.py     # 获取ERA5数据，校验并输出到data/weather_refresh/
│
├── .venv/                         # Python解释器及依赖环境，不是项目业务代码
└── .idea/                         # PyCharm自动管理的项目设置
```

各级 `__pycache__/` 和 `*.pyc` 是自动生成的Python缓存，不是数据源；虚拟环境和IDE目录中的自动管理文件不逐一展开。

## 项目概述

面向滨海度假目的地比较的交互式数据分析项目，研究对象为湛江、北海、三亚、青岛、舟山和大连。通过2025年气象数据与城市空间距离，支持城市对比、月份初选和每日指标查看。

技术栈：**Python 3.13 · Streamlit · Plotly · pandas**。采用模块化单体结构，Python负责页面与计算，本地CSV/JSON提供数据，无需独立前端构建、数据库或账户服务。

| 模块 | 功能 |
| --- | --- |
| 天气与气候 | 气温折线、降水柱状对比、日照热力图、月度湿度展示 |
| 每日观测 | 城市与日历选日，横排显示气温与降水、日照、湿度三个仪表 |
| 月份筛选 | 按四项天气偏好筛选城市月份，下拉查看候选月数据 |
| 交通与可达性 | 中国地图、城市方向连线、直线距离排名及分布箱线图 |
| 数据导出 | 每日记录、月度汇总、城市摘要展示及相关CSV下载 |

当前为本地分析应用。热指数、实时交通、航班高铁时刻、票价、等时圈及AI分析尚未接入。

## 快速启动

已验证环境为Windows、Python 3.13。依赖版本固定在 [requirements.txt](requirements.txt)。在项目根目录执行：

```powershell
# 创建环境（已有项目环境时跳过）
py -3.13 -m venv .venv

# 安装依赖
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 启动应用
.\.venv\Scripts\python.exe run.py
```

打开 **http://127.0.0.1:8601**。PyCharm用户选择 `.venv/Scripts/python.exe` 作为解释器，安装依赖后右键运行 `run.py` 即可。无需激活虚拟环境或修改PowerShell执行策略。

服务运行期间保持进程开启；终端按 `Ctrl+C` 或在PyCharm停止运行。修改未生效时先刷新页面，再停止旧服务并重新启动。不要直接使用 `python app.py` 启动页面。

端口被占用时，停止本项目的旧进程，或指定其他端口：

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --server.port=8602
```

Linux/macOS可用 `python3.13 -m venv .venv` 创建环境，再通过 `.venv/bin/python` 执行相同安装与启动步骤；尚未完成跨平台专门验证。

## 数据与运行机制

### 数据来源

| 数据 | 位置 | 用途 |
| --- | --- | --- |
| 六城每日天气，2190条 | `data/weather/weather_daily_2025.csv` | 唯一天气运行数据源 |
| 月度汇总，72条 | `data/weather/weather_monthly_2025.csv` | 离线核对，页面不读取 |
| 接口原始响应 | `data/weather/daily_raw/` | 保留每日气象与小时湿度原始值 |
| 来源与校验信息 | `data/weather/data_manifest.json` | 请求链接、获取时间、模型、数量、SHA256 |
| 城市坐标与省界 | `modules/traffic/assets/` | 地图展示与球面距离计算 |

天气统一来自 [Open-Meteo历史接口](https://open-meteo.com/en/docs/historical-weather-api)，固定ERA5模型、Asia/Shanghai时区，覆盖2025年全年。数据是代表点附近的网格再分析及衍生值，非站点实测或全市平均。详细字段见 [数据说明](data/weather/数据说明.txt)；交通资源说明见 [交通模块说明](modules/traffic/README.md)。

### 计算流程

```text
run.py → app.py → 公共布局与业务页面
                    ├─ 天气：每日主表 → 校验 → 月度聚合 → 图表/摘要/月份筛选
                    │                └──────────────→ 每日仪表/每日下载
                    └─ 交通：城市坐标与省界 → 距离矩阵 → 地图/排名/箱线图
```

| 指标 | 计算口径 |
| --- | --- |
| 气温 | 日均、日最高、日最低分别按日求月均；跨月温度按天数加权，单位℃ |
| 降水 | 日累计求和得到月累计，单位毫米 |
| 日照 | 接口秒数转为小时；逐日求和为月累计，取平均为日均日照 |
| 湿度 | 当地每日24个小时值生成日统计，再由完整日均值计算月均，单位% |
| 距离 | 城市代表坐标经Haversine公式计算球面直线距离，单位千米 |

月均日最高温不是当月极端最高温；日照时长不是白昼或紫外线指标；湿度不直接表示闷热程度。月份筛选为个人偏好比较，不是官方舒适标准。2025年结果不代表长期气候或未来预报。空间距离和地图弧线不代表真实交通路线与耗时。

### 数据更新

```powershell
.\.venv\Scripts\python.exe tools/fetch_daily_weather.py
```

工具从现有每日主表读取城市坐标，固定获取2025年ERA5数据，生成到 `data/weather_refresh/`，不会自动覆盖现用数据。请求参数相同的成功响应会复用；需要全新请求时，先将该输出目录另存。

只有全部城市校验成功后才能使用输出。更新时停止服务，将每日表、月度核对表、原始响应和来源清单作为同一批数据替换，保留字段说明后重启核对。缺失数据不填零，也不由月均值反推每日值。当前工具不支持无主表初始化或任意年份参数。

## 开发与维护

遵循现有依赖方向：**页面组织 → 数据加载/分析 → 图表组件**。公共布局放在 `frontend/`，业务代码放在 `modules/`，数据存放在 `data/`。新增板块通过 `app.py` 注册路由，并在 `frontend/layout.py` 添加导航。

| 修改目标 | 对应文件 |
| --- | --- |
| 公共导航与外观 | `frontend/layout.py`、`frontend/styles/dark.css` |
| 天气区域顺序与数据下载 | `modules/weather/page.py` |
| 主图选择与每日仪表 | `explorer_panel.py`、`instrument_panel.py` |
| 气象计算与月份筛选 | `daily_data.py`、`analysis.py`、`holiday_panel.py` |
| 地图与距离分析 | `modules/traffic/page.py`、`map_chart.py`、`distance_analysis.py` |

**验证：**开发过程中已通过Streamlit AppTest检查主要天气视图、日期选择、月份筛选和交通页面；仓库尚无统一测试套件或CI。提交修改时说明改动与验证结果，涉及统计时核对逐日总量、月度汇总和加权均值。

**排错：**页面无法访问先检查运行日志和端口；依赖缺失时用同一解释器安装依赖；数据错误时检查每日主表与字段完整性；首次启动Email提示可留空回车；无候选月份时调整筛选条件。

**贡献：**问题报告应包含环境版本、复现步骤、预期行为及报错。数据修改必须提供来源、采集时间、单位和校验结果。不要提交虚拟环境、IDE个人设置、缓存、密钥或临时日志。

**授权：**项目尚未设置 `LICENSE`，不能视为已正式开源授权。公开发布前由所有者确定代码许可证，并核实第三方数据与地图的使用、署名和再分发条件。
