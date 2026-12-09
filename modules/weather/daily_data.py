"""统一逐日数据验证与月度聚合。图表仅使用本模块生成的月表。"""
from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / 'data/weather'
DAILY_FILE = DATA_DIR / 'weather_daily_2025.csv'
DAILY_METRICS = ['日平均气温_摄氏度','日最高气温_摄氏度','日最低气温_摄氏度','日累计降水量_毫米','日照时长_小时','日平均相对湿度_百分比','日最高相对湿度_百分比','日最低相对湿度_百分比']

def read_daily(path=DAILY_FILE):
    data = pd.read_csv(path)
    required = ['城市','日期','省份','查询纬度','查询经度','有效小时数'] + DAILY_METRICS
    missing = set(required) - set(data.columns)
    if missing:
        raise ValueError('逐日数据缺少字段：' + '、'.join(sorted(missing)))
    dates = pd.to_datetime(data['日期'], errors='raise')
    if data.duplicated(['城市','日期']).any():
        raise ValueError('逐日数据存在重复城市日期')
    for col in DAILY_METRICS:
        data[col] = pd.to_numeric(data[col], errors='raise')
        if not np.isfinite(data[col]).all():
            raise ValueError(f'{col}存在缺失或无效数值')
    if not data['有效小时数'].eq(24).all():
        raise ValueError('湿度日统计必须包含完整24小时，不以零填补缺失')
    for col in DAILY_METRICS[-3:]:
        if not data[col].between(0,100).all():
            raise ValueError('相对湿度超出0—100%')
    if (data['日累计降水量_毫米'] < 0).any() or not data['日照时长_小时'].between(0,24).all():
        raise ValueError('降水或日照范围异常')
    if not ((data[DAILY_METRICS[2]] <= data[DAILY_METRICS[0]]) & (data[DAILY_METRICS[0]] <= data[DAILY_METRICS[1]])).all():
        raise ValueError('气温最低、均值、最高关系异常')
    data['年份'], data['月份'] = dates.dt.year, dates.dt.month
    for (_, year), part in data.groupby(['城市','年份']):
        expected = pd.date_range(f'{year}-01-01', f'{year}-12-31').strftime('%Y-%m-%d')
        if set(part['日期']) != set(expected):
            raise ValueError('逐日数据不完整：必须覆盖整年每一天')
    return data.sort_values(['城市','日期']).reset_index(drop=True)

def aggregate_monthly(daily):
    """均值按完整日等权；降水/日照求和，不对中间结果舍入。"""
    records = []
    for (city,year,month), group in daily.groupby(['城市','年份','月份'],sort=False):
        first = group.iloc[0]
        n = len(group)
        row = {'省份':first['省份'],'城市':city,'年份':int(year),'月份':int(month),
            '月平均气温_摄氏度':group[DAILY_METRICS[0]].mean(),
            '月平均日最高气温_摄氏度':group[DAILY_METRICS[1]].mean(),
            '月平均日最低气温_摄氏度':group[DAILY_METRICS[2]].mean(),
            '月累计降水量_毫米':group[DAILY_METRICS[3]].sum(),
            '月平均每日降水量_毫米每天':group[DAILY_METRICS[3]].mean(),
            '有效天数':n,'应有天数':pd.Period(f'{year}-{month:02d}').days_in_month,
            '查询纬度':first['查询纬度'],'查询经度':first['查询经度'],
            '月累计日照小时数':group[DAILY_METRICS[4]].sum(),
            '日均日照小时数':group[DAILY_METRICS[4]].mean(),
            '月平均相对湿度_百分比':group[DAILY_METRICS[5]].mean(),
            '有效小时数':int(group['有效小时数'].sum()),'月天数':n}
        for key in ['返回网格纬度','返回网格经度','数据来源','来源链接','获取时间_UTC','数据类型']:
            if key in group: row[key] = first[key]
        records.append(row)
    result = pd.DataFrame(records)
    front = ['省份','城市','年份','月份','月平均气温_摄氏度','月平均日最高气温_摄氏度','月平均日最低气温_摄氏度','月累计降水量_毫米','月平均每日降水量_毫米每天','月累计日照小时数','日均日照小时数','月平均相对湿度_百分比','有效天数','应有天数','有效小时数','查询纬度','查询经度']
    return result[front + [c for c in result.columns if c not in front]]

def load_monthly():
    return aggregate_monthly(read_daily())
