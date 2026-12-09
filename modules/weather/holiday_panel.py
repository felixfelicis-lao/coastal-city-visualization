"""四项月度气象指标的透明偏好筛选，不生成虚构宜游评分。"""
import pandas as pd
import streamlit as st
from .constants import TEMP,RAIN

def render_holiday(filtered,cities):
    st.subheader('度假月份筛选 · 四项天气一起看')
    rh='月平均相对湿度_百分比'
    data=filtered.copy()
    st.caption('四项指标统一由每日数据汇总；在所选城市和月份内，寻找符合月度偏好的候选，不表示当月每一天都符合。')
    with st.expander('调整度假偏好',expanded=True):
        a,b=st.columns(2)
        low,high=a.slider('月均温范围（℃）',0,35,(18,28),key='holiday_temp_v2')
        max_rh=b.slider('月平均湿度不超过（%）',40,100,80,key='holiday_rh_v2')
        c,d=st.columns(2)
        min_sun=c.slider('日均日照至少（小时）',0.0,14.0,6.0,.5,key='holiday_sun_v2')
        max_rain=d.slider('月累计降水不超过（毫米）',0,800,150,10,key='holiday_rain_v2')
        st.caption('默认值是可修改的筛选示例，不是官方宜游或医学舒适标准；湿度上限仅表示个人偏好。')
    checks=pd.DataFrame({'气温':data[TEMP].between(low,high),'湿度':data[rh]<=max_rh,'日照':data['日均日照小时数']>=min_sun,'降水':data[RAIN]<=max_rain})
    data['符合项数']=checks.sum(axis=1)
    matches=data[data['符合项数']==4].sort_values([RAIN,'城市','月份'])
    a,b,c=st.columns(3)
    a.metric('参与比较',f'{len(data)} 个城市月份')
    b.metric('四项全部符合',f'{len(matches)} 个')
    c.metric('涉及城市',f'{matches["城市"].nunique()} 座')
    if matches.empty:
        st.info('当前没有四项全部符合的月份，请调整偏好后查看。')
    else:
        st.markdown('**各城市可优先考虑的月份**')
        st.caption('每座城市列出符合条件的全部月份，可通过下拉框查看各月数据；月份按时间排序，不代表推荐排名。')
        candidates=[city for city in cities if city in set(matches['城市'])]
        for offset in range(0,len(candidates),3):
            cols=st.columns(3)
            for col,city in zip(cols,candidates[offset:offset+3]):
                rows=matches[matches['城市']==city]
                with col:
                    with st.container(border=True):
                        st.markdown(f'### {city}')
                        st.markdown('**'+ '、'.join(f'{int(m)}月' for m in sorted(rows['月份'])) +'**')
                        st.caption('四项均符合当前偏好')
                        available_months=sorted(rows['月份'].astype(int).tolist())
                        month_key=f'holiday_city_month_{city}'
                        if st.session_state.get(month_key) not in available_months:
                            st.session_state[month_key]=available_months[0]
                        chosen=st.selectbox('查看月份',available_months,format_func=lambda m:f'{m}月',key=month_key)
                        best=rows[rows['月份']==chosen].iloc[0]
                        st.write(f'月均温 {best[TEMP]:.1f} ℃　｜　湿度 {best[rh]:.0f}%')
                        st.write(f'日照 {best["日均日照小时数"]:.1f} 小时/日')
                        st.write(f'月降水 {best[RAIN]:.1f} 毫米')
    st.caption('这是2025年月度天气回顾，不是未来出行预报。月均气温与湿度不能还原每日闷热程度，月累计降水也不代表雨日数量；结果用于月份初选。')
