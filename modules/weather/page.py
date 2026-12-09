"""天气板块前端：控件、指标、图表和表格的编排。"""
from pathlib import Path
import streamlit as st
from frontend.layout import render_header
from .constants import TEMP, RAIN, ORDER
from .data_loader import load_weather_data
from .analysis import weighted_temperature, filter_data, mean_city_rainfall, city_summary
from .holiday_panel import render_holiday
from .explorer_panel import render_explorer
from .instrument_panel import render_instruments

def render():
    css=(Path(__file__).parent/'styles.css').read_text(encoding='utf-8')
    st.markdown(f'<style>{css}</style>',unsafe_allow_html=True)
    with st.container(key='weather_compact'):
        _render_content()

def _render_content():
    try:
        daily, data = load_weather_data()
    except Exception as exc:
        st.error(f'无法读取数据：{exc}')
        st.info('请检查项目内的 CSV 文件、字段名称和数值。')
        st.stop()

    with st.sidebar:
        years = sorted(data['年份'].unique().tolist())
        year = st.selectbox('分析年份',years,index=len(years)-1)
        available = data.loc[data['年份']==year,'城市'].unique().tolist()
        available = [c for c in ORDER if c in available]+sorted(set(available)-set(ORDER))
        cities = st.multiselect('对比城市',available,default=available,placeholder='请选择城市')
        start,end = st.slider('月份范围',1,12,(1,12),format='%d月')
        st.divider()
        st.caption('图例可点击隐藏曲线；图表支持悬停、框选缩放和图片下载。')
        st.caption('内置数据：ERA5 再分析，经 Open-Meteo 获取。')

    render_header(year, start, end)
    if not cities:
        st.info('请在左侧至少选择一座城市。')
        st.stop()

    months = list(range(start,end+1))
    filtered = filter_data(data, year, cities, months)
    if filtered.empty:
        st.warning('当前筛选范围没有记录，请调整月份。')
        st.stop()
    expected = len(cities)*len(months)
    complete = len(filtered)==expected
    if not complete:
        st.warning(f'当前范围应有 {expected} 条记录，实际 {len(filtered)} 条。缺失月份留空，统计只覆盖已有记录。')
    cols = st.columns(4)
    cols[0].metric('已选城市',f'{len(cities)} 座')
    cols[1].metric('月度记录',f'{len(filtered)} / {expected}')
    cols[2].metric('加权均温（℃）',f'{weighted_temperature(filtered):.1f}')
    rain_mean = mean_city_rainfall(filtered)
    cols[3].metric('城市平均降水（mm）',f'{rain_mean:.1f}')
    st.caption('气温按自然月天数加权；降水先对各城市所选月份求和，再对有记录的城市等权平均。')

    overview, details, method = st.tabs(['气候趋势','城市摘要与数据','来源与统计方法'])
    with overview:
        render_explorer(data,filtered,year,cities,months)
        st.divider()
        render_instruments(daily)
        st.divider()
        render_holiday(filtered,cities)
    with details:
        st.subheader('所选时间范围的城市摘要')
        st.dataframe(city_summary(filtered, cities),width='stretch',hide_index=True)
        st.caption('若出现并列最高值，表中显示最早月份。')
        st.subheader('逐日汇总的月度记录')
        # 页面表格与下载共用同一份列范围，包含“查询经度”。
        display_cols = list(data.columns[:data.columns.get_loc('查询经度') + 1])
        st.dataframe(filtered[display_cols],width='stretch',hide_index=True)
        st.download_button('下载筛选数据 CSV',filtered[display_cols].to_csv(index=False).encode('utf-8-sig'),
                           file_name=f'climate_{year}_{start:02d}-{end:02d}.csv',mime='text/csv')
        st.subheader('统一每日数据')
        selected_daily = daily[(daily['年份']==year)&daily['城市'].isin(cities)&daily['月份'].isin(months)]
        daily_cols = list(selected_daily.columns[:selected_daily.columns.get_loc('查询经度')+1])
        st.caption('每日一条记录；气温单位℃、降水单位毫米、日照单位小时、相对湿度单位%。来源与完整请求记录见“来源与统计方法”。')
        st.dataframe(selected_daily[daily_cols],width='stretch',hide_index=True)
        st.download_button('下载统一每日数据 CSV',selected_daily[daily_cols].to_csv(index=False).encode('utf-8-sig'),file_name=f'weather_daily_{year}_{start:02d}-{end:02d}.csv',mime='text/csv',key='daily_weather_download')
    with method:
        st.markdown('''
    **内置数据**：湛江、北海、三亚、青岛、舟山、大连，2025 年 1—12 月，共 2190 条逐日记录；图表的 72 条月记录全部从逐日主表实时汇总。

    **来源**：[Open-Meteo 历史天气接口](https://open-meteo.com/en/docs/historical-weather-api)，固定 ERA5 模型；
    [ECMWF / Copernicus ERA5 产品](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview)。

    - 月平均气温：当月日平均气温的算术平均，单位 ℃。
    - 月累计降水量：当月每日降水量之和，单位 mm，包含降雨和融雪水当量。
    - 日照：接口秒数除以3600得到每日小时数；月累计为每日之和，日均值为月累计除以当月有效天数。日照不是白昼长度。
    - 湿度：当地时间00—23时的24个小时值计算日均、日最高、日最低；月均湿度为完整逐日均值的平均。相对湿度不是闷热指数。
    - 质量检查：每城365天、每日24小时；无重复、无缺失，缺失不填零，不用旧月表补齐。
    - 原始响应、请求参数、获取时间和SHA256见 data/weather/daily_raw 与 data_manifest.json。
    - 区间气温：用各月自然天数加权，避免把二月和三十一天的月份当作等长时段。
    - 数据对应各城市选定代表点附近网格，不是整个行政区域的空间平均，也不是气象站直接实测。
    - 2025 年单年数据只能描述该年天气特征，不能单独确定长期最佳旅游季节。

    ''')
