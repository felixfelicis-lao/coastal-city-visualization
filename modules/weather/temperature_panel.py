"""气温视图：气温折线主图。"""
import streamlit as st
from frontend.i18n import PLOTLY_CONFIG
from .constants import TEMP
from .charts import chart

def render_temperature(filtered, cities, months):
    st.subheader('气温轨迹')
    st.caption('月平均气温 · 加粗圆点表示各城市所选月份内的最高与最低值，悬停查看数值；并列极值均标出')
    figure=chart(filtered,cities,months,TEMP)
    figure.update_layout(height=390)
    st.plotly_chart(figure,width='stretch',theme=None,config=PLOTLY_CONFIG,key='temperature')
