"""独立每日仪表：选择完整主表中的城市与日期，不依赖主图筛选。"""
import math
from datetime import date as Date
import plotly.graph_objects as go
import streamlit as st
from .constants import ORDER

def gauge(value,lo,hi,unit,color,key):
    fig=go.Figure(go.Indicator(mode='gauge+number',value=float(value),
        number=dict(suffix=' '+unit,valueformat='.1f',font=dict(size=26,color='#eef6ff')),
        gauge=dict(axis=dict(range=[lo,hi],tickvals=[lo,(lo+hi)/2,hi],tickfont=dict(size=10,color='#a3b5c9')),
            bar=dict(color=color,thickness=.65),bgcolor='#24364b',borderwidth=0,
            threshold=dict(value=float(value),line=dict(color='#f6fbff',width=3),thickness=.9))))
    fig.update_layout(height=175,margin=dict(l=26,r=26,t=28,b=0),paper_bgcolor='rgba(0,0,0,0)',font=dict(color='#b9cce0'))
    st.plotly_chart(fig,width='stretch',theme=None,config={'displayModeBar':False,'staticPlot':True},key=key)

def render_instruments(daily):
    st.markdown('### 每日指标仪表')
    st.caption('独立选择城市和日期，不随上方图表切换。')
    cities=[c for c in ORDER if c in set(daily['城市'])]
    if st.session_state.get('daily_instrument_city') not in cities:
        st.session_state.daily_instrument_city=cities[0]
    city_col,date_col,_=st.columns([1,1,1])
    with city_col:
        city=st.selectbox('仪表城市',cities,key='daily_instrument_city')
    subset=daily[daily['城市']==city]
    dates=sorted(subset['日期'].tolist())
    lower,upper=Date.fromisoformat(dates[0]),Date.fromisoformat(dates[-1])
    key='daily_instrument_calendar'
    current=st.session_state.get(key)
    if not isinstance(current,Date) or not lower<=current<=upper:
        st.session_state[key]=lower
    with date_col:
        selected=st.date_input('观测日期',min_value=lower,max_value=upper,format='YYYY/MM/DD',key=key)
    if selected is None:
        st.info('请选择观测日期。')
        return
    rows=subset[subset['日期']==selected.isoformat()]
    if rows.empty:
        st.info('该日期暂无数据，请选择其他日期。')
        return
    row=rows.iloc[0]
    st.caption(f'{city} · {selected:%Y年%m月%d日} · 三项仪表使用同一天的数据')
    # 全数据固定量程，切换城市日期不改变刻度。
    low=min(-10,math.floor(daily['日最低气温_摄氏度'].min()/10)*10)
    high=max(40,math.ceil(daily['日最高气温_摄氏度'].max()/10)*10)
    panels=st.columns(3,gap='medium')
    with panels[0]:
        with st.container(border=True,height=315):
            st.markdown('**🌡️ 气温与降水**')
            gauge(row['日平均气温_摄氏度'],low,high,'℃','#f0b763','daily_temp_gauge')
            st.caption(f"日最低 {row['日最低气温_摄氏度']:.1f}℃　/　日最高 {row['日最高气温_摄氏度']:.1f}℃")
            st.markdown(f"🌧️ 日累计降水　**{row['日累计降水量_毫米']:.1f} 毫米**")
    with panels[1]:
        with st.container(border=True,height=315):
            st.markdown('**☀️ 日照时长**')
            gauge(row['日照时长_小时'],0,24,'小时','#f3ce70','daily_sun_gauge')
            st.caption('当日累计日照，不是白昼长度。')
    with panels[2]:
        with st.container(border=True,height=315):
            st.markdown('**💧 空气湿润程度**')
            gauge(row['日平均相对湿度_百分比'],0,100,'%','#51cfbf','daily_rh_gauge')
            st.caption(f"日最低 {row['日最低相对湿度_百分比']:.0f}%　/　日最高 {row['日最高相对湿度_百分比']:.0f}%")
    st.caption('每日ERA5数据；仪表表示日均温、日照与日均湿度，色彩不代表舒适或风险等级。')
