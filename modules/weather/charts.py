"""Plotly图表构建，返回Figure供页面展示。"""
import plotly.graph_objects as go
from .constants import COLORS

def chart(frame, cities, months, field, bars=False):
    fig = go.Figure()
    for city in cities:
        values = frame[frame['城市']==city].set_index('月份').reindex(months)[field]
        color = COLORS.get(city,'#cbd5e1')
        unit = 'mm' if bars else '℃'
        args = dict(x=months, y=values, name=city, marker_color=color,
                    hovertemplate=f'<b>{city}</b>　%{{x:d}}月<br>降水量　%{{y:.2f}} {unit}<extra></extra>')
        if bars:
            fig.add_trace(go.Bar(**args))
        else:
            # 每座城市在当前筛选月份内独立计算极值；并列极值全部突出。
            valid = values.dropna()
            high = valid.max() if not valid.empty else None
            low = valid.min() if not valid.empty else None
            sizes, widths, labels = [], [], []
            for value in values:
                is_high = high is not None and value == high
                is_low = low is not None and value == low
                extreme = is_high or is_low
                sizes.append(15 if extreme else 7)
                widths.append(3 if extreme else 0)
                labels.append('　最高 / 最低' if is_high and is_low else
                              '　最高' if is_high else '　最低' if is_low else '')
            args['hovertemplate'] = (
                f'<b>{city}</b>　%{{y:.2f}} ℃%{{customdata}}<extra></extra>'
            )
            fig.add_trace(go.Scatter(
                **args, mode='lines+markers', connectgaps=False,
                line=dict(color=color, width=3), customdata=labels,
                marker=dict(size=sizes, line=dict(color='#F4F8FF', width=widths)),
            ))
    fig.update_layout(template='plotly_dark', paper_bgcolor='#111a28', plot_bgcolor='#111a28',
                      font=dict(family='Microsoft YaHei, sans-serif',color='#cbd8e8',size=14),
                      height=430, margin=dict(l=25,r=25,t=20,b=25),
                      legend=dict(orientation='h',y=-.18,x=0), barmode='group',
                      hovermode='x unified' if not bars else 'closest',
                      hoverlabel=dict(bgcolor='#172438', bordercolor='#405570',
                                      font=dict(family='Microsoft YaHei, sans-serif', size=14, color='#EDF4FF'),
                                      align='left', namelength=-1))
    fig.update_xaxes(title='月份',tickmode='array',tickvals=months,
                     ticktext=[f'{m}月' for m in months],showgrid=False,
                     hoverformat='d', unifiedhovertitle=dict(text='<b>%{x:d}月</b>'))
    fig.update_yaxes(title='降水量（mm）' if bars else '气温（℃）',
                     gridcolor='#263246',zerolinecolor='#455268')
    if bars: fig.update_yaxes(rangemode='tozero')
    return fig

