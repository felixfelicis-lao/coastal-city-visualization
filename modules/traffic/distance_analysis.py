"""基于城市代表坐标的球面距离，单位千米。"""
from math import radians,sin,cos,asin,sqrt
import pandas as pd
DESTINATIONS=['湛江','北海','三亚','青岛','舟山','大连']

def distance_km(a,b):
    lat1,lat2=map(radians,[a['latitude'],b['latitude']])
    dlat=lat2-lat1
    dlon=radians(b['longitude']-a['longitude'])
    h=sin(dlat/2)**2+cos(lat1)*cos(lat2)*sin(dlon/2)**2
    return 6371.0088*2*asin(sqrt(min(1,max(0,h))))

def distance_matrix(cities):
    lookup={c['name']:c for c in cities}
    return pd.DataFrame({d:{c['name']:distance_km(c,lookup[d]) for c in cities} for d in DESTINATIONS})
