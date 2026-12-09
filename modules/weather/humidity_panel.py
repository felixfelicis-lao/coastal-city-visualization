"""相对湿度月度分析，数据来自同源ERA5小时值。"""
import streamlit as st
import plotly.graph_objects as go
from frontend.i18n import PLOTLY_CONFIG
from .constants import TEMP

def render_humidity(filtered,cities,months):
    st.subheader('空气湿润程度 · 六城月度仪表')
    merged=filtered.copy()
    if merged.empty:
        st.info('当前范围暂无湿度数据。')
        return
    month=st.selectbox('查看月份',months,format_func=lambda m:f'{m}月',key='humidity_gauge_month')
    current=merged[merged['月份']==month].set_index('城市')
    st.caption('每个仪表独立表示相对湿度，范围0—100%；下方同时显示该月平均气温。')
    for offset in range(0,len(cities),3):
        columns=st.columns(3)
        for col,city in zip(columns,cities[offset:offset+3]):
            if city not in current.index: continue
            row=current.loc[city]
            humidity=float(row['月平均相对湿度_百分比'])
            temperature=float(row[TEMP])
            with col:
                with st.container(border=True):
                    st.markdown(f'**{city} · {month}月**')
                    gauge=go.Figure(go.Indicator(mode='gauge+number',value=humidity,number=dict(suffix='%',font=dict(size=34,color='#eaf5ff')),gauge=dict(axis=dict(range=[0,100],tickvals=[0,50,100],tickfont=dict(size=11,color='#9eb0c7')),bar=dict(color='#62cbbb',thickness=.65),bgcolor='#26354b',borderwidth=0)))
                    gauge.update_layout(height=155,margin=dict(l=28,r=28,t=28,b=5),paper_bgcolor='#111c2c',font=dict(color='#d7e5f6'))
                    st.plotly_chart(gauge,width='stretch',theme=None,config={'displayModeBar':False,'staticPlot':True},key=f'humidity_gauge_{city}')
                    st.markdown(f'月平均气温　**{temperature:.1f} ℃**')
                    st.caption(f'月平均相对湿度 {humidity:.1f}%')
    st.caption('读图方式：弧线越满表示相对湿度越高。结合气温观察高温、高湿是否并存；相对湿度不是空气中水分的体积占比，也不能直接等同于闷热程度。')
    st.download_button('下载筛选湿度数据',merged[['城市','年份','月份',TEMP,'月平均相对湿度_百分比']].to_csv(index=False).encode('utf-8-sig'),'humidity_selected.csv','text/csv',key='humidity_download')
    with st.expander('湿度统计说明'):
        st.write('与气温一致：Open-Meteo历史接口，固定ERA5、原城市代表坐标、Asia/Shanghai时区。读取统一逐日主表；2米相对湿度小时值按当地日期汇总逐日均值，再汇总月均值。每城已验证8760小时、365天完整。属于网格再分析数据，不是气象站实测。')
