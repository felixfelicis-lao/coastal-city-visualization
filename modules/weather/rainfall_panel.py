"""降水展示组件：单城观察或自选城市对比。"""
import streamlit as st
from frontend.i18n import PLOTLY_CONFIG
from .constants import RAIN
from .charts import chart

def render_rainfall(frame, cities, months):
    st.subheader('降水节律')
    mode = st.radio('查看方式', ['单城查看', '多城对比'], horizontal=True, key='rain_mode')
    available = [city for city in cities if city in frame['城市'].unique()]
    if not available:
        st.info('当前范围没有降水记录。')
        return
    if mode == '单城查看':
        if st.session_state.get('rain_city') not in available:
            st.session_state['rain_city'] = available[0]
        selected = [st.selectbox('选择查看城市', available, key='rain_city')]
        st.caption(f'{selected[0]} · 月累计降水量；柱顶显示数值，单位为毫米。')
    else:
        if 'rain_compare' not in st.session_state:
            st.session_state['rain_compare'] = available[:3]
        else:
            st.session_state['rain_compare'] = [c for c in st.session_state['rain_compare'] if c in available]
        selected = st.multiselect('选择对比城市', available, key='rain_compare', placeholder='请选择需要对比的城市')
        st.caption('同月并列比较，共用纵轴。建议选择 2—3 座城市；候选城市与左侧筛选同步。')
        if not selected:
            st.info('请选择至少一座城市进行降水对比。')
            return
    figure = chart(frame, selected, months, RAIN, True)
    figure.update_layout(bargap=0.35, bargroupgap=0.12, showlegend=len(selected)>1)
    if len(selected)==1:
        figure.update_traces(texttemplate='%{y:.1f}', textposition='outside', cliponaxis=False,
                             textfont=dict(size=13,color='#DCE8F7'))
        peak=frame.loc[frame['城市']==selected[0],RAIN].max()
        figure.update_yaxes(range=[0,max(float(peak)*1.18,1)])
    else:
        figure.update_layout(hovermode='x unified')
        for trace in figure.data:
            trace.hovertemplate=f'<b>{trace.name}</b>　%{{y:.2f}} 毫米<extra></extra>'
    figure.update_layout(height=390)
    st.plotly_chart(figure,width='stretch',theme=None,config=PLOTLY_CONFIG,key='rainfall')
