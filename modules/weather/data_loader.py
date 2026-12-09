"""天气数据统一入口：仅读取新逐日主表，不接收旧月表。"""
from .daily_data import read_daily, aggregate_monthly

def load_weather_data():
    """返回经校验的每日数据，以及从其计算的月度数据。"""
    daily = read_daily()
    return daily, aggregate_monthly(daily)
