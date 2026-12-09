"""交通空间距离：单地图联动与目的地比较。"""
from pathlib import Path
from math import hypot
import streamlit as st
import plotly.graph_objects as go
from frontend.i18n import PLOTLY_CONFIG
from .data_loader import load_map,load_cities
from .map_chart import make_map,STYLES
from .distance_analysis import distance_matrix,DESTINATIONS

def render():
    st.markdown(f'<style>{(Path(__file__).parent/"styles.css").read_text(encoding="utf-8")}</style>',unsafe_allow_html=True)
    with st.container(key='traffic_compact'):
        _render_content()

def _render_content():
    cities=load_cities()['cities']
    lookup={c['name']:c for c in cities}
    matrix=distance_matrix(cities)
    st.markdown('<div class="eyebrow">交通与可达性 / 城市空间距离</div><div class="hero-title">从你的城市，寻找更近的海岸</div>',unsafe_allow_html=True)
    st.caption('比较到六个滨海目的地的空间距离，为目的地初选提供参考。')
    a,b=st.columns([2,3])
    origin=a.selectbox('从哪里出发',list(lookup),key='traffic_origin')
    threshold=b.slider('关注距离范围（千米）',200,3000,1000,100,key='traffic_radius')
    ranked=matrix.loc[origin].drop(labels=[origin],errors='ignore').sort_values()
    a,b,c=st.columns(3)
    a.metric('最近的滨海目的地',ranked.index[0])
    b.metric('直线距离',f'{ranked.iloc[0]:.0f} 千米')
    c.metric(f'{threshold} 千米内目的地',f'{int((ranked<=threshold).sum())} 座')
    st.caption('以城市代表坐标计算球面直线距离；不代表驾车里程、票价或交通耗时。出发地为研究城市时，排名排除自身。')
    shown=[lookup[n] for n in dict.fromkeys([origin]+DESTINATIONS)]
    fig,_=make_map(load_map(),shown,list(STYLES),True,origin)
    center_x=sum(lookup[n]["longitude"] for n in ranked.index)/len(ranked)
    center_y=sum(lookup[n]["latitude"] for n in ranked.index)/len(ranked)
    for name,km in ranked.items():
        target=lookup[name]
        x0,y0=lookup[origin]['longitude'],lookup[origin]['latitude']
        x1,y1=target['longitude'],target['latitude']
        dx,dy=x1-x0,y1-y0
        length=hypot(dx,dy)
        # 选择远离目的地群中心的一侧，让弧线向外展开。
        nx,ny=-dy/length,dx/length
        mx,my=(x0+x1)/2,(y0+y1)/2
        if nx*(mx-center_x)+ny*(my-center_y)<0:
            nx,ny=-nx,-ny
        bulge=min(6.0,max(.55,length*.24))
        cx,cy=mx+nx*bulge,my+ny*bulge
        # 曲线两端留白；箭头与城市圆点不重叠。
        end_t=max(.82,1-.35/length)
        start_t=min(.12,.2/length)
        ts=[start_t+(end_t-start_t)*i/79 for i in range(80)]
        xs=[(1-t)**2*x0+2*(1-t)*t*cx+t*t*x1 for t in ts]
        ys=[(1-t)**2*y0+2*(1-t)*t*cy+t*t*y1 for t in ts]
        color='#64cdbf' if km<=threshold else '#71839e'
        fig.add_trace(go.Scatter(x=xs,y=ys,mode='lines',line=dict(color=color,width=2.1,shape='linear'),opacity=.9,hovertemplate=f'{origin} → {name}<br>直线距离 {km:.0f} 千米<extra></extra>',showlegend=False))
        # 小方向标记嵌在弧线约 76% 处，终点不再堆叠大箭头。
        arrow_i=60
        fig.add_trace(go.Scatter(x=xs[arrow_i-1:arrow_i+1],y=ys[arrow_i-1:arrow_i+1],mode='markers',marker=dict(symbol='arrow',size=[0,11],angleref='previous',color=color,line=dict(width=0)),opacity=.9,hoverinfo='skip',showlegend=False))
    # 标记与文字最后绘制，避免连线盖住城市名称。
    city_traces=[t for t in fig.data if t.mode=='markers+text']
    other_traces=[t for t in fig.data if t.mode!='markers+text']
    fig.data=tuple(other_traces+city_traces)
    if 'traffic_map_reset' not in st.session_state:
        st.session_state.traffic_map_reset=0
    fig.update_layout(height=650,dragmode=False,margin=dict(l=4,r=4,t=8,b=8),uirevision=f'clear-{origin}-{st.session_state.traffic_map_reset}')
    with st.container(key='traffic_map_card',border=True):
        st.markdown(f'**{origin} → 六座滨海城市**')
        st.caption('青绿弧线：关注范围内 · 灰蓝弧线：范围外 · 小箭头表示前往方向，弧线仅示意空间关系')
        st.plotly_chart(fig,width='stretch',theme=None,config={**PLOTLY_CONFIG,'scrollZoom':False,'doubleClick':False,'displayModeBar':False},key='traffic_national_fixed_map')
        st.caption('固定全国视图 · 保持纵横比例 · 悬停查看距离，滚轮上下浏览页面。')
    st.subheader('去哪里更近')
    bar=go.Figure(go.Bar(x=ranked.tolist(),y=ranked.index.tolist(),orientation='h',marker_color=['#45D6C0' if v<=threshold else '#52637c' for v in ranked],text=[f'{v:.0f} 千米' for v in ranked],textposition='outside',textfont=dict(size=14,color='#e3edf9'),width=.48,marker_cornerradius=7,cliponaxis=False,hovertemplate='%{y}<br>%{x:.1f} 千米<extra></extra>'))
    bar.update_layout(height=330,paper_bgcolor='#111c2c',plot_bgcolor='#111c2c',font=dict(color='#d7e5f6',size=14),margin=dict(l=75,r=65,t=38,b=55),dragmode=False,bargap=.5,hoverlabel=dict(bgcolor='#203148',font_size=14),uirevision='ranking-fixed-'+origin,yaxis=dict(autorange='reversed',fixedrange=True,tickfont=dict(size=15),showgrid=False,automargin=True),xaxis=dict(title='直线距离（千米）',range=[0,float(max(ranked.max(),threshold))*1.25],fixedrange=True,gridcolor='#26354a',zeroline=False,tickformat=',.0f'))
    bar.add_vline(x=threshold,line_dash='dot',line_color='#a99be8',annotation_text=f'关注范围 {threshold} 千米',annotation_font_color='#c6b8f1')
    st.plotly_chart(bar,width='stretch',theme=None,config={**PLOTLY_CONFIG,'displayModeBar':False,'scrollZoom':False,'doubleClick':False},key='traffic_distance_bars_v2')
    st.caption(f'距{origin}最近的是{ranked.index[0]}，约{ranked.iloc[0]:.0f}千米；紫色虚线表示当前关注距离。')
    st.subheader('六个目的地的整体距离分布')
    sample=matrix.drop(index=DESTINATIONS,errors='ignore')
    st.caption(f'统一使用 {len(sample)} 座客源城市进行比较，排除六个研究城市自身；此图不随上方单个出发城市或关注距离变化。')
    ordered=sample.median().sort_values().index.tolist()
    box=go.Figure()
    for dest in ordered:
        distances=sample[dest]
        box.add_trace(go.Box(x=distances.tolist(),name=dest,orientation='h',boxpoints=False,quartilemethod='linear',hoverinfo='skip',whiskerwidth=.65,fillcolor='rgba(69,214,192,.22)',line=dict(color='#65cdbf',width=2),showlegend=False))
        q1,median,q3=distances.quantile([.25,.5,.75]).tolist()
        box.add_trace(go.Scatter(x=[q1,median,q3],y=[dest]*3,mode='markers',marker=dict(size=10,color='#65cdbf',opacity=.01),customdata=[[float(distances.min()),q1,median,q3,float(distances.max())]]*3,hovertemplate='<b>%{y}</b><br>最近距离：%{customdata[0]:.1f} 千米<br>下四分位数：%{customdata[1]:.1f} 千米<br>中位数：%{customdata[2]:.1f} 千米<br>上四分位数：%{customdata[3]:.1f} 千米<br>最远距离：%{customdata[4]:.1f} 千米<extra></extra>',showlegend=False))
        box.add_trace(go.Scatter(x=[float(distances.min()),float(distances.max())],y=[dest,dest],mode='markers',marker=dict(size=8,color='#b8a5ed',symbol='diamond'),customdata=[[distances.idxmin(),'最近'],[distances.idxmax(),'最远']],hovertemplate='%{y}<br>%{customdata[1]}客源城市：%{customdata[0]}<br>%{x:.0f} 千米<extra></extra>',showlegend=False))
    box.update_layout(height=360,paper_bgcolor='#111c2c',plot_bgcolor='#111c2c',font=dict(color='#d7e5f6',size=14),margin=dict(l=75,r=35,t=20,b=55),dragmode=False,hovermode='closest',hoverlabel=dict(bgcolor='#203148',font=dict(size=14,family='Microsoft YaHei'),align='left'),xaxis=dict(title='到客源城市的直线距离（千米）',rangemode='tozero',fixedrange=True,gridcolor='#26354a'),yaxis=dict(categoryorder='array',categoryarray=ordered,autorange='reversed',fixedrange=True))
    st.plotly_chart(box,width='stretch',theme=None,config={**PLOTLY_CONFIG,'displayModeBar':False,'scrollZoom':False,'doubleClick':False},key='traffic_destination_boxplot')
    st.caption('按距离中位数从近到远排序。箱内线为中位数；箱体覆盖中间50%的客源城市，越宽表示距离差异越大。须线采用1.5倍四分位距规则；紫色菱形单独标出实际最小值和最大值。')
    medians=sample.median().sort_values()
    spreads=(sample.quantile(.75)-sample.quantile(.25)).sort_values()
    st.info(f'在当前客源样本中，{medians.index[0]}的距离中位数最低（{medians.iloc[0]:.0f}千米），整体空间距离相对较近；{spreads.index[0]}的中间50%距离跨度最小（{spreads.iloc[0]:.0f}千米），客源距离更集中。')
    st.caption('各客源城市等权比较，未按人口或游客数量加权；空间距离较近不等于交通更便利。')
    st.download_button('下载城市距离对比数据',matrix.round(1).rename_axis('出发城市').to_csv().encode('utf-8-sig'),'城市距离对比.csv','text/csv')
