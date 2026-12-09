"""日照数据读取与月度热力图。"""
import streamlit as st
import plotly.graph_objects as go
from frontend.i18n import PLOTLY_CONFIG

def render_sunshine(year,cities,months,data):
    st.subheader('追光日历 · 六城日照对比')
    selected=data[(data['年份']==year)&data['城市'].isin(cities)&data['月份'].isin(months)]
    if selected.empty:
        st.info('当前筛选范围暂无日照数据。')
        return
    metric=st.radio('日照统计方式',['日均日照小时数','月累计日照小时数'],horizontal=True,key='sunshine_metric')
    grid=selected.pivot(index='城市',columns='月份',values=metric).reindex(index=cities,columns=months)
    fig=go.Figure(go.Heatmap(z=grid.to_numpy().tolist(),x=[f'{m}月' for m in months],y=cities,text=grid.round(1).to_numpy().tolist(),texttemplate='%{text:.1f}',textfont=dict(size=14),xgap=5,ygap=5,zmin=float(data[metric].min()),zmax=float(data[metric].max()),colorscale=[[0,'#263879'],[.25,'#247b9b'],[.5,'#49bfa9'],[.75,'#efb651'],[1,'#da653b']],colorbar=dict(title='小时'),hovertemplate='%{y} · %{x}<br>'+metric+'：%{z:.1f} 小时<extra></extra>'))
    fig.update_layout(height=max(280,len(cities)*45+100),paper_bgcolor='#111c2c',plot_bgcolor='#111c2c',font=dict(color='#e2eafa',size=14),margin=dict(l=65,r=30,t=50,b=25),xaxis=dict(side='top',fixedrange=True,type='category'),yaxis=dict(autorange='reversed',fixedrange=True,type='category'),dragmode=False)
    st.plotly_chart(fig,width='stretch',theme=None,config={**PLOTLY_CONFIG,'scrollZoom':False,'displayModeBar':False},key='sunshine_calendar_contrast')
    st.caption('蓝色 → 青绿 → 橙色：日照由短到长。色标固定使用六城2025年完整数据的最小值与最大值，颜色不代表舒适度或晒伤风险。')
    st.download_button('下载筛选日照数据',selected[['城市','年份','月份','月累计日照小时数','日均日照小时数','有效天数','查询纬度','查询经度']].to_csv(index=False).encode('utf-8-sig'),f'sunshine_{year}.csv','text/csv',key='sunshine_download')
    with st.expander('日照统计说明'):
        st.markdown('来源与气温一致：[Open-Meteo历史天气接口](https://open-meteo.com/en/docs/historical-weather-api)，固定ERA5、相同城市坐标与Asia/Shanghai时区。逐日日照秒数除以3600得到小时，月累计为逐日之和，日均为月累计除以当月天数。已核验每城365天完整。日照由辐射阈值推算，属于再分析衍生数据，不是站点实测；2025年结果仅反映该年情况。')

        st.markdown('**如何判断过晒？** 日照时长不能直接给出安全暴晒时长；应参考紫外线指数及实际户外暴露。WHO建议紫外线指数达到3及以上时采取防晒措施。[WHO说明](https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation)。本数据没有紫外线指数，因此不将小时数划分为舒适或过晒。')
