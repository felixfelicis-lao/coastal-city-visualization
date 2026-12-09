"""下拉选择天气主图；全宽图表，仪表由页面独立编排。"""
import streamlit as st
from .temperature_panel import render_temperature
from .rainfall_panel import render_rainfall
from .sunshine_panel import render_sunshine
from .humidity_panel import render_humidity

def render_explorer(data, filtered, year, cities, months):
    st.markdown('### 天气观测台')
    selector,_=st.columns([1,2])
    with selector:
        selected=st.selectbox('选择观测内容',['气温轨迹','降水节律','追光日历','空气湿润程度'],key='weather_view_select')
    if selected=='气温轨迹': render_temperature(filtered,cities,months)
    elif selected=='降水节律': render_rainfall(filtered,cities,months)
    elif selected=='追光日历': render_sunshine(year,cities,months,data)
    else: render_humidity(filtered,cities,months)
