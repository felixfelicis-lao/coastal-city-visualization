"""使用同源边界与坐标绘制离线中国城市分布图。"""
import plotly.graph_objects as go

STYLES={
    '研究城市':('#45D6C0','star',16),
    '省会 / 首府':('#A9BFFF','circle',8),
    '直辖市':('#C5A0FF','diamond',11),
    '经济重点城市':('#FFBC69','square',9),
    '特别行政区':('#F182AD','diamond',9),
}

def make_map(geo, cities, selected_roles, names, focus):
    fig=go.Figure()
    boundary_points=[]
    for feature in geo['features']:
        geometry=feature.get('geometry') or {}
        kind=geometry.get('type')
        coordinates=geometry.get('coordinates',[])
        if kind=='Polygon': polygons=[coordinates]
        elif kind=='MultiPolygon': polygons=coordinates
        else: continue
        for polygon in polygons:
            ring=polygon[0]
            boundary_points.extend(ring)
            fig.add_trace(go.Scatter(x=[p[0] for p in ring],y=[p[1] for p in ring],
                mode='lines',fill='toself',fillcolor='#17273B',line=dict(color='#405773',width=.7),
                hoverinfo='skip',showlegend=False))
    grouped={k:[] for k in STYLES}
    visible=[]
    for city in cities:
        matches=[r for r in STYLES if r in city['roles'] and r in selected_roles]
        if not matches: continue
        # 多重身份只画一次；研究城市优先保留醒目标记。
        role='研究城市' if '研究城市' in city['roles'] else matches[0]
        grouped[role].append(city); visible.append(city)
    for role,rows in grouped.items():
        if not rows: continue
        color,symbol,size=('#45D6C0','circle',11) if role=='研究城市' else ('#B7C9E2','circle',7)
        fig.add_trace(go.Scatter(x=[c['longitude'] for c in rows],y=[c['latitude'] for c in rows],
            name=role,mode='markers+text',
            text=[c['name'] if names or '研究城市' in c['roles'] or c['name']==focus else '' for c in rows],
            textposition='top center',textfont=dict(size=14,color=color),
            marker=dict(color=color,symbol=symbol,size=[size+5 if c['name']==focus else size for c in rows],line=dict(color='#0B1019',width=1)),
            customdata=[[c['name'],c['province'],'、'.join(c['roles'])] for c in rows],
            hovertemplate='<b>%{customdata[0]}</b><br>%{customdata[1]}<extra></extra>'))
    fig.update_layout(height=800,paper_bgcolor='#0B1019',plot_bgcolor='#0B1019',
        margin=dict(l=0,r=0,t=5,b=5),dragmode=False,
        font=dict(color='#D7E5F6',family='Microsoft YaHei'),
        showlegend=False,hoverlabel=dict(bgcolor='#172438',font_size=14),
        uirevision='traffic-map-bounded-pan')
    # 根据完整边界留白，包含南海岛屿；初始显示完整地图，支持滚轮缩放与有限范围平移。
    xs,ys=zip(*[(p[0],p[1]) for p in boundary_points])
    fig.update_xaxes(range=[72,138],minallowed=40,maxallowed=165,visible=False,constrain='domain',domain=[0,1],fixedrange=True)
    fig.update_yaxes(range=[1,55],minallowed=-15,maxallowed=70,visible=False,scaleanchor='x',scaleratio=1.12,constrain='domain',domain=[0,1],fixedrange=True)
    return fig,visible
