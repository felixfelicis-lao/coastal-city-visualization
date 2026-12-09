# 交通与可达性

- `page.py`：唯一页面入口，出发地和距离筛选、中国地图弧线、距离排名、目的地距离分布与下载。
- `data_loader.py`：读取assets中的地图与城市目录。
- `distance_analysis.py`：Haversine球面距离及六目的地距离矩阵。
- `map_chart.py`：地图几何、城市标记与标签。
- `styles.css`：地图容器局部样式。
- `assets/cities.json`：城市代表坐标及来源。
- `assets/china_provinces.geojson`：省级边界。

所有距离单位为千米，代表球面直线距离；弧线仅表达城市关系，不是真实交通路线。
不含实时航班、铁路或路网时间；等时圈尚未实施。

历史备份目录已按用户要求删除；不影响现版本运行，工程内不再保留这些旧版本用于回退。
