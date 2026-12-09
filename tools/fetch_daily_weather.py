"""重新获取同源ERA5数据；全部核验成功后才输出正式CSV。"""
import sys, json, time, hashlib
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import urlopen
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / 'modules/weather'))
from daily_data import read_daily, aggregate_monthly

out = ROOT / 'data/weather_refresh'
raw = out / 'daily_raw'
raw.mkdir(parents=True,exist_ok=True)
daily_source = pd.read_csv(ROOT / 'data/weather/weather_daily_2025.csv')
locations = daily_source.drop_duplicates('城市')[['省份','城市','查询纬度','查询经度']]
all_days, manifests = [], []
for loc in locations.to_dict('records'):
    city = loc['城市']
    params = dict(latitude=loc['查询纬度'],longitude=loc['查询经度'],start_date='2025-01-01',end_date='2025-12-31',models='era5',timezone='Asia/Shanghai',temperature_unit='celsius',precipitation_unit='mm',daily='temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum,sunshine_duration',hourly='relative_humidity_2m')
    url = 'https://archive-api.open-meteo.com/v1/archive?' + urlencode(params)
    path = raw / f'{city}.json'
    if path.exists():
        saved=json.loads(path.read_text(encoding='utf-8'))
        assert saved['request_url']==url
    else:
        for attempt in range(5):
            try:
                with urlopen(url,timeout=20) as response:
                    body=json.load(response)
                saved={'request_url':url,'retrieved_utc':datetime.now(timezone.utc).isoformat(),'response':body}
                path.write_text(json.dumps(saved,ensure_ascii=False),encoding='utf-8')
                break
            except Exception as exc:
                print(city, 'retry', attempt+1, type(exc).__name__, flush=True)
                if attempt==4: raise
                time.sleep(2*(attempt+1))
    body=saved['response']
    assert body['utc_offset_seconds']==28800
    assert body['daily_units']['sunshine_duration']=='s'
    assert body['daily_units']['precipitation_sum']=='mm'
    assert body['daily_units']['temperature_2m_mean']=='°C'
    assert body['hourly_units']['relative_humidity_2m']=='%'
    d=pd.DataFrame(body['daily']).rename(columns={'time':'日期','temperature_2m_mean':'日平均气温_摄氏度','temperature_2m_max':'日最高气温_摄氏度','temperature_2m_min':'日最低气温_摄氏度','precipitation_sum':'日累计降水量_毫米'})
    d['日照时长_小时']=d.pop('sunshine_duration')/3600
    h=pd.DataFrame(body['hourly'])
    assert len(h)==8760 and h['relative_humidity_2m'].notna().all()
    assert pd.to_datetime(h['time']).tolist()==pd.date_range('2025-01-01','2025-12-31 23:00',freq='h').tolist()
    h['日期']=h['time'].str[:10]
    rh=h.groupby('日期')['relative_humidity_2m'].agg(**{'日平均相对湿度_百分比':'mean','日最高相对湿度_百分比':'max','日最低相对湿度_百分比':'min','有效小时数':'count'}).reset_index()
    d=d.merge(rh,on='日期',validate='one_to_one')
    for key,value in loc.items(): d[key]=value
    d['返回网格纬度'],d['返回网格经度']=body['latitude'],body['longitude']
    d['数据来源']='Open-Meteo / ECMWF ERA5'
    d['数据类型']='网格再分析及衍生值（非站点实测）'
    d['来源链接'],d['获取时间_UTC']=url,saved['retrieved_utc']
    all_days.append(d)
    manifests.append({'城市':city,'请求链接':url,'获取时间_UTC':saved['retrieved_utc'],'有效日数':len(d),'有效小时数':len(h),'原始文件':f'daily_raw/{city}.json','SHA256':hashlib.sha256(path.read_bytes()).hexdigest()})
    print(city,len(d),len(h),flush=True)
daily=pd.concat(all_days,ignore_index=True)
front=['省份','城市','日期']+[c for c in daily.columns if c.startswith('日') and c!='日期']+['有效小时数','查询纬度','查询经度']
daily=daily[front+[c for c in daily.columns if c not in front]]
daily.to_csv(out/'weather_daily_2025.csv',index=False,encoding='utf-8-sig')
daily=read_daily(out/'weather_daily_2025.csv')
assert len(daily)==2190 and daily['城市'].nunique()==6
monthly=aggregate_monthly(daily)
assert len(monthly)==72
monthly.to_csv(out/'weather_monthly_2025.csv',index=False,encoding='utf-8-sig')
(out/'data_manifest.json').write_text(json.dumps({'模型':'ERA5','时区':'Asia/Shanghai','起止日期':['2025-01-01','2025-12-31'],'逐日行数':2190,'月度行数':72,'缺失处理':'不插值、不填零；缺失即拒绝发布','来源':manifests},ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS: 2190 daily rows, 72 monthly rows',flush=True)
