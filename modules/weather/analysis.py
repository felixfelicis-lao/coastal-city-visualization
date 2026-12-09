"""天气统计与筛选；纯数据逻辑，不执行页面操作。"""
import pandas as pd
from .constants import TEMP, RAIN

def weighted_temperature(frame):
    return float((frame[TEMP] * frame['月天数']).sum() / frame['月天数'].sum())


def filter_data(data, year, cities, months):
    return data[(data["年份"] == year) & data["城市"].isin(cities) & data["月份"].isin(months)].copy()

def mean_city_rainfall(frame):
    return float(frame.groupby("城市")[RAIN].sum().mean())

def city_summary(frame, cities):
    summary=[]
    for city in cities:
        part=frame[frame['城市']==city]
        if part.empty: continue
        hot=part.loc[part[TEMP].idxmax()]
        wet=part.loc[part[RAIN].idxmax()]
        summary.append({'城市':city,'有效月份':len(part),'加权均温（℃）':round(weighted_temperature(part),2),
                        '累计降水（mm）':round(part[RAIN].sum(),2),
                        '最暖月':f'{int(hot["月份"])}月','最多降水月':f'{int(wet["月份"])}月'})
    return pd.DataFrame(summary)
